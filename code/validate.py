"""Generate synthetic inputs from the schema only and test the production CLI."""
import csv
import hashlib
import json
from pathlib import Path
import platform
import subprocess
import sys
import tempfile

import matplotlib
import numpy as np
import scipy
from scipy.stats import poisson

import analyse as a


def close(actual, expected, tolerance=1e-9):
    np.testing.assert_allclose(actual, expected, atol=tolerance, rtol=0)
    return float(np.max(np.abs(np.subtract(actual, expected))))


def known():
    errors = {}
    u = np.linspace(0, 3*np.pi, 301)
    stopped = a.losses(u, 1/1.267, "M")
    osc = a.losses(u, 1/1.267, "O")
    errors["pre_minimum"] = close(stopped[:51], osc[:51], 1e-12)
    for shape in [stopped, *a.losses(u, 1/1.267, "P")]:
        a.require(np.diff(shape) >= -1e-12, "monotone loss")
    rng = np.random.default_rng(42)
    weight = rng.uniform(.5, 2, (21, 6))
    r = a.response([.01, .07, .02], 1., np.ones(240), np.eye(240))
    h = a.SUM @ ((weight[:, :, None]*np.exp(-a.E)).sum(1) @ r.T)
    errors["unit_survival"] = close(a.ratios(h, a.SUM @ weight.sum(1, keepdims=True)), 0)
    raw = rng.integers(0, 100, size=(21, 240, 2))
    sums = np.stack([sum(raw[:, i] for i in range(lo, lo+10)) for lo in range(26, 146, 10)], axis=1)
    errors["paired_bins"] = close(a.rebin(raw), sums)
    y = np.tile([300., 200., 100.], 3)[:, None]*np.ones((9, 12))
    j = a.jacobian(y)
    hand = np.array([[-1/500, -1/500, 1/100], [-1/300, 1/200, 0]])
    v = (j*(y+10).ravel()) @ j.T
    errors["shared_near"] = close(v[np.ix_([0, 36], [0, 36])], hand @ np.diag([310, 210, 110]) @ hand.T)
    mean, cov = a.condition(np.array([2., 0.]), np.zeros((1, 2)), np.array([[1., .5], [.5, 1.]]), [0], [1])
    errors["conditioning"] = close([mean.item(), cov.item()], [1., .75])
    pure, geo = a.tails(6, 3., 0), a.tails(6, 3., 3.)
    errors["poisson"] = close([pure["upper"], pure["lower"]], [poisson.sf(5, 3), poisson.cdf(6, 3)], 1e-10)
    errors["geometric"] = close([geo["upper"], geo["lower"]], [.75**6, 1-.75**7], 1e-10)
    errors["transfer"] = close(a.transfer(.1, .5, 2.4), 1., 1e-10)
    errors["quadrature"] = close(a.GH_W.sum(), 1., 1e-10)
    threshold = next(i for i in range(101) if a.tails(i, 10., 2.)["upper"] < .01)
    fp, power = [a.tails(threshold, m, 2.)["upper"] for m in (10., 35.)]
    a.require(fp < .01 and power > .8, "power")
    return dict(max_absolute_errors=errors, monotone=True, gamma=dict(threshold=threshold,
                false_positive=fp, power=power, null_mean=10, alternative_mean=35, sigma=2))


def recovery():
    rng = np.random.default_rng(11032)
    x = np.linspace(100, 1000, 10)
    v = np.eye(10)*.005**2
    params = a.grid("O")
    truth = np.array([.1, .0025])

    def means(k, points):
        amp, m = points.T
        return np.log(1-amp[:, None]*a.losses(x, m, k)
                      -a.solar(amp[:, None])*np.sin(1.267*.000076*x)**2)

    models = {k: means(k, params) for k in "OM"}
    report = dict(seed=11032, draws_per_truth=1024, true_A_m=truth, sigma=.005, x=x)
    for family in "OM":
        draws = means(family, truth[None, :])+rng.normal(0, .005, (1024, 2, 10))
        scores, estimates = [], []
        for batch in np.split(draws, 32):
            logs = {}
            for k, model in models.items():
                _, lw = a.train(batch[:, 0], model, v)
                logs[k] = a.log_density(batch[:, 1], model, v, lw)
                if k == family:
                    estimates.append(np.exp(lw) @ params)
            scores.extend(logs["O"]-logs["M"])
        errors = np.vstack(estimates)-truth
        bias = errors.mean(0)
        pref = np.mean(np.array(scores) > 3)
        report[family] = dict(bias_A_m=bias, scatter_A_m=errors.std(0, ddof=1),
                              prefer_O=pref, prefer_M=np.mean(np.array(scores) < -3))
        a.require(abs(bias) < [.02, .0003], "training posterior bias")
        a.require(pref > .8 if family == "O" else pref < .05, "predictive preference")
    return report


def mock(root):
    """Artificial tables. Geometry and counts here serve only as parser fixtures."""
    rows = {k: [] for k in a.HEAD}
    for i, (p, ad) in enumerate(a.ACTIVE):
        rows["exposure"].append([p, ad, 40, 35, 1., 12])
        for k in range(6):
            rows["paths"].append([p, ad, f"R{k+1}", 300*int(ad[2])+60*k+int(ad[3]), 1.e8*(i+10)])
        for src in a.BG:
            rows["rates"].append([p, ad, src, .2, .03])
        for j in range(240):
            c = 0 if j < 14 else 400//int(ad[2])**2+j%3
            rows["spectra"].append([p, ad, j, j/20, (j+1)/20, c, *([0 if j < 14 else 1/226]*5)])
    rows["edges"] = [[x] for x in [.7, *[1.3+i/4 for i in range(25)], 12.]]
    rows["controls"] = [[k, v, .3] for k, v in zip(a.CTRL, [.01, .07, .02, 1, 1, 1, 1])]
    rows["nonlinearity"] = [[1.022+.024*j, .99, .98, 1., .995, .992] for j in range(458)]
    vessel = np.eye(240)
    vessel[:, :20] = 0
    rows["iav"] = .9*vessel+.1*np.roll(vessel, -1, axis=0)
    for i, stage in enumerate(a.STAGES):
        rows["selection"].append([stage, 72-i*8 if i else "-", 8, 2, 2, 1, 13])
    rows["errors"] = [[label, 4+i, 7+i] for i, label in enumerate(a.ERR)]
    rows["inputs"] = [[label, x, x*.05, x*.08] for label, x in zip(a.PARAM, [5, .15, .55, 2.1])]
    files = []
    (root/"files").mkdir(parents=True)
    for i, (key, header) in enumerate(a.HEAD.items(), 1):
        content = [header.split(), *rows[key]]
        raw = "".join("\t".join(map(str, r))+"\n" for r in content).encode()
        digest = hashlib.sha256(raw).hexdigest()
        path = f"files/{i:04d}-{digest}"
        (root/path).write_bytes(raw)
        files.append(dict(path=f"data/{key}.tsv", sealed_path=path, sha256=digest, bytes=len(raw),
                          role="fixture", version="synthetic", retrieval_date="2000-01-01", source_url_or_id="mock"))
    record = dict(schema_version=1, files=files, manifest_sha256="0"*64)
    a.write_json(root/"SEALED-RECORD.json", record)
    return record


def cli(tmp):
    store, out = tmp/"mock", tmp/"output-payload"
    record = mock(store)
    subprocess.run([sys.executable, "-B", a.__file__, store, out], check=True)
    expected = ["results/analysis.json", "results/figures/test.pdf", "results/observations.tsv"]
    a.require(sorted(str(x.relative_to(out)) for x in out.rglob("*") if x.is_file()) == expected, "output paths")
    analysis = json.loads((out/expected[0]).read_text())
    json.dumps(analysis, allow_nan=False)
    cases = analysis["daya_bay"]["scenarios"]
    a.require(set(cases) == set(a.SCENARIOS) and all(set(c["fits"]) == set("OMP") for c in cases.values()),
              "all Daya Bay comparisons")
    a.require(len(analysis["T2K"]["scenarios"]) == 4 and len(analysis["T2K"]["transfer"]["points"]) == 27,
              "T2K scenarios")
    close(np.array(cases["split_covariance"]["V"])[0:12, 12:24], 0)
    with (out/expected[2]).open() as stream:
        obs = list(csv.DictReader(stream, delimiter="\t"))
    a.require(len(obs) == 108+72+48, "observations")
    targets = [row for row in obs if row["type"] == "target"]
    for k in "OMP":
        close(np.array([float(r[k]) for r in targets]), cases["baseline"]["fits"][k]["target"]["mean"])
    pdf = (out/expected[1]).read_bytes()
    a.require(pdf.startswith(b"%PDF") and pdf.rstrip().endswith(b"%%EOF"), "PDF")
    labels = subprocess.check_output(["pdftotext", out/expected[1], "-"], text=True)
    a.require(all(label in labels for label in ["Daya Bay", "Six detectors", "Seven detectors",
              "Oscillation", "Stopped dip", "Power plateau", "MeV"]), "plot labels")
    entry = record["files"][0]
    path = store/entry["sealed_path"]
    bad = path.read_bytes().replace(b"AD11", b"AD99", 1)
    path.write_bytes(bad)
    for expected_message in ["data/spectra.tsv integrity", "spectra keys"]:
        try:
            a.read_tables(store)
        except ValueError as exc:
            a.require(str(exc) == expected_message, "failure reason")
        else:
            raise AssertionError("corrupt store accepted")
        entry["sha256"] = hashlib.sha256(bad).hexdigest()
        a.write_json(store/"SEALED-RECORD.json", record)
    return dict(outputs=expected, observations=len(obs), pdf_labels=True, hash_rejected=True,
                malformed_key_rejected=True, daya_scenarios=len(cases), t2k_scenarios=4, tables=len(record["files"]))


if __name__ == "__main__":
    report = dict(software=dict(python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__,
                                matplotlib=matplotlib.__version__), checks=known(), recovery=recovery())
    with tempfile.TemporaryDirectory() as temp:
        report["mock"] = cli(Path(temp))
    report["status"] = "passed"
    a.write_json(Path(sys.argv[1]), report)
