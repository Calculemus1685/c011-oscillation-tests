"""Post-review checks only. Run after replay.py with the same output directory."""
import json
from pathlib import Path
import sys

import numpy as np
from scipy.special import logsumexp
from scipy.stats import binomtest

import analyse as a
from replay import CODE, verify

N, SEED = 8192, 11033
T, U = a.T, a.U


def block(v, idx):
    return v[np.ix_(idx, idx)]


def contrast_report(run):
    y = np.array(run["y"])[U]
    v = block(np.array(run["V"]), U)
    c = np.array(run["candidates"])
    j = a.jacobian(c-np.array(run["backgrounds"]))[U]
    counting = (j*c.ravel()) @ j.T
    totals = c[[2, 8]].sum(axis=1)
    result = {"far_candidates": totals}
    for name, weights in (("equal", [.5, .5]), ("candidates", totals/totals.sum()),
                          ("six", [1., 0.]), ("seven", [0., 1.])):
        line = a.CONTRAST * (2*np.repeat(weights, 12))

        def sigma(cov):
            return np.sqrt(np.diag(line @ cov @ line.T))

        sd = sigma(v)
        observed = line @ y
        predicted = {}
        for family in "OMP":
            fit = run["fits"][family]["target"]
            predicted[family] = dict(mean=line @ fit["mean"], sd=sigma(fit["covariance"]))
        checks = dict(run["support_checks"])
        checks.update(turnover=np.all(observed > 2*sd), positive=np.all(predicted["O"]["mean"] > 0))
        result[name] = dict(weights=weights, observed=observed, sd=sd, z=observed/sd,
                            counting_sd=sigma(counting), counting_share=(sigma(counting)/sd)**2,
                            predicted=predicted, support=all(checks.values()))
    np.testing.assert_allclose(result["equal"]["observed"], run["observed_contrasts"])
    np.testing.assert_allclose(result["equal"]["sd"], run["observed_sd"])
    return result


def gains(y, models, v, omit=None):
    """Conditional log density equals joint minus training log density.

    Normalizations cancel between models. Work in whitened coordinates and
    drop the data-only norm. Average over the full grid with equal prior mass.
    """
    t = T[T % 12 != omit]
    u = U[U % 12 != omit]
    values = np.zeros((len(y), 3))
    for sign, idx in ((1, np.r_[t, u]), (-1, t)):
        L = np.linalg.cholesky(block(v, idx))
        x = np.linalg.solve(L, y[:, idx].T).T
        for column, family in enumerate("OMP"):
            z = np.linalg.solve(L, models[family][:, idx].T).T
            half = .5*(z*z).sum(1)
            for i in range(0, len(y), 256):
                s = slice(i, i+256)
                values[s, column] += sign*logsumexp(x[s] @ z.T-half, axis=1)
    return values[:, :1]-values[:, 1:]


def direct(y, models, v, omit=None):
    """Independent check of the vectorized score using the frozen conditional routine."""
    t, u = T[T % 12 != omit], U[U % 12 != omit]
    scores = []
    for family in "OMP":
        model = models[family]
        _, lw = a.train(y[t], model[:, t], block(v, t))
        h, d = a.condition(y, model, v, t, u)
        scores.append(a.log_density(y[u], h, d, lw))
    return scores[0]-np.array(scores[1:])


def validate():
    rng = np.random.default_rng(42)
    models = {k: rng.normal(size=(n, 72)) for k, n in zip("OMP", [10, 10, 40])}
    x = rng.normal(size=(72, 72))
    v = x.T @ x+np.eye(72)
    y = rng.normal(size=(2, 72))
    for omit in (None, 0, 7):
        np.testing.assert_allclose(gains(y, models, v, omit), [direct(u, models, v, omit) for u in y],
                                   atol=1e-10, rtol=0)


def rate(mask):
    n = int(mask.sum())
    ci = binomtest(n, len(mask)).proportion_ci(method="wilson", confidence_level=.95)
    return dict(n=n, fraction=n/len(mask), wilson95=list(ci))


def support_extras(y, model, v):
    _, lw = a.train(y[T], model[:, T], block(v, T))
    target = a.predict(y, model, v, U, lw)
    return (np.all(a.CONTRAST @ target["mean"] > 0) and target["adequacy"] > .05 and
            a.predict(y, model, v, a.NEAR, lw)["adequacy"] > .05)


def power(y, models, v, baseline):
    rng = np.random.default_rng(SEED)
    sd = a.contrast(y[U], block(v, U))[1]
    result = dict(n_each=N, seed=SEED, order="OMP", truths={})
    for family in "OMP":
        model = models[family]
        chi, _ = a.train(y[T], model[:, T], block(v, T))
        i = chi.argmin()
        draws = model[i] + rng.standard_normal((N, 72)) @ np.linalg.cholesky(v).T
        delta = gains(draws, models, v)
        np.testing.assert_allclose(delta[0], direct(draws[0], models, v), atol=1e-9, rtol=0)
        low, high = (draws[:, U] @ a.CONTRAST.T > 2*sd).T
        wins = (delta > 3).all(axis=1)
        joint = low & high & wins
        full = joint.copy()
        for row in np.flatnonzero(joint):
            full[row] = support_extras(draws[row], models["O"], v)
        result["truths"][family] = dict(
            parameters=a.grid(family)[i], low=rate(low), high=rate(high),
            both_contrasts=rate(low & high), both_gains=rate(wins), four=rate(joint),
            baseline_support=rate(full), gains_at_least_observed=rate((delta >= baseline).all(1)))
        print("Finished", family, flush=True)
    return result


def main(root):
    validate()
    data, hashes = a.read_tables(root)
    frozen = json.loads((root/"results/analysis.json").read_text())
    if hashes != frozen["table_sha256"]:
        raise ValueError("Mismatched tables")
    record = json.loads((CODE/"METHOD.freeze.json").read_text())
    for row in record["sealed_record"]["files"]:
        if row["path"] in hashes:
            verify(root/"files"/Path(row["path"]).name, row)
    cases = frozen["daya_bay"]["scenarios"]
    base = cases["baseline"]
    contrasts = {name: contrast_report(run) for name, run in cases.items()}
    y, v = np.array(base["y"]), np.array(base["V"])
    models, *_ = a.forward(data, "baseline", a.observed(data, "baseline")[2])
    reference = [base["O_advantage"]["target"][k] for k in "MP"]
    np.testing.assert_allclose(gains(y[None], models, v)[0], reference, atol=1e-9, rtol=0)
    deleted = []
    for b in range(12):
        pair = gains(y[None], models, v, b)[0]
        np.testing.assert_allclose(pair, direct(y, models, v, b), atol=1e-9, rtol=0)
        deleted.append(dict(bin=b+1, lower_MeV=a.EDGES[b], gains=pair))
    shifts = {}
    for shift in (-.010, -.015):
        z = y.copy()
        z[[0, 12, 24]] += shift
        shifts[str(shift)] = gains(z[None], models, v)[0]
    out = dict(order="Gains O over M, O over P. Periods six, seven. Contrasts low, high in log units.",
               baseline_gains=reference, contrasts=contrasts, omissions=deleted, shifts=shifts,
               power=power(y, models, v, reference))
    a.write_json(root/"results/sensitivity.json", out)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
