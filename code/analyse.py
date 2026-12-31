"""T011 frozen offline analysis. All vector orderings follow SCHEMA.md."""
import argparse
import csv
import hashlib
import itertools
import json
from pathlib import Path

import numpy as np
from scipy.special import logsumexp, ndtr, roots_hermitenorm
from scipy.stats import chi2, nbinom, poisson

PER = (6, 8, 7)
ADS = "AD11 AD12 AD21 AD22 AD31 AD32 AD33 AD34".split()
ACTIVE = [(str(p), a) for p in PER for a in ADS
          if not (p == 6 and a in ("AD22", "AD34") or p == 7 and a == "AD11")]
DET = np.array([ADS.index(a) for p, a in ACTIVE])
HALL = np.array([3*PER.index(int(p)) + int(a[2])-1 for p, a in ACTIVE])
SUM = np.eye(9)[HALL].T
BG = "accidentals alpha_neutron amc fast_neutrons lithium_helium".split()
CTRL = "a_nonuniform b_stat c_noise efficiency_factor energy_scale_factor thermal_power accidental_scale".split()
STAGES = "fv fcfv single electron momentum no_decay energy pi0_veto".split()
MC = "appearance_cc mu_cc beam_e_cc nc total_mc".split()
ERR = "beam_near beam_no_near unshared_xsec far_transport total".split()
PARAM = "null_events reactor_sin2_2theta13 mu_sin2_theta23 mu_abs_dm32_milli".split()
HEAD = dict(spectra="period ad bin low high candidates "+" ".join(BG),
            rates="period ad source per_day sigma_day",
            exposure="period ad live_days effective_days proton_factor daily_accidentals",
            paths="period ad core metres emitted", edges="edge_MeV",
            controls="parameter nominal sigma_percent", nonlinearity="MeV nominal pull0 pull1 pull2 pull3",
            iav=" ".join(f"in{i}" for i in range(240)),
            selection="stage observed "+" ".join(MC), errors="component nominal_pct null_pct",
            inputs="parameter value minus plus")
EDGES = 1.3 + .5*np.arange(13)
T = np.arange(12, 24)
U = np.r_[0:12, 24:36]
NEAR = np.arange(36, 72)
CONTRAST = np.zeros((2, 24))
CONTRAST[:, [2, 3, 14, 15]] = -.25
CONTRAST[0, [0, 12]] = .5
CONTRAST[1, np.r_[8:12, 20:24]] = .125
A = np.arange(41)*.005
M = .001 + np.arange(61)*.00005
P = [.5, 1., 2., 4.]
Z = (np.arange(240)+.5)/20
E = Z[20:] + .782
SCENARIOS = ["baseline", "split_covariance", "period_accidentals", "identity_light",
             "scale_085", "scale_150", "core_tilt"]


def require(test, label):
    if not np.all(test):
        raise ValueError(label)


class Undefined(Exception):
    """A valid table need not identify a finite comparison."""


def positive(x, label):
    if not (np.isfinite(x).all() and np.all(x > 0)):
        raise Undefined(label)
    return x


def read_tables(root):
    record = json.loads((root/"SEALED-RECORD.json").read_text())
    require(record["schema_version"] == 1, "record version")
    files = {f["path"]: f for f in record["files"]}
    require(len(files) == len(record["files"]), "duplicate path")
    data, hashes = {}, {}
    for key, header in HEAD.items():
        name = f"data/{key}.tsv"
        f = files[name]
        path = root/f["sealed_path"]
        require(path.parent == root/"files" and path.resolve().parent == root.resolve()/"files"
                and not path.is_symlink() and path.is_file(), name)
        raw = path.read_bytes()
        hashes[name] = hashlib.sha256(raw).hexdigest()
        require(f["bytes"] == len(raw) and hashes[name] == f["sha256"], name+" integrity")
        require(raw.endswith(b"\n") and b"\r" not in raw, name)
        lines = [row.split("\t") for row in raw.decode().splitlines()]
        require(lines.pop(0) == header.split() and all(len(r) == len(header.split()) for r in lines), name)
        data[key] = lines

    def table(key, keys, shape):
        rows = data[key]
        require(len(rows) == len(keys), key+" count")
        n = len(keys[0])
        require([tuple(r[:n]) for r in rows] == keys, key+" keys")
        if key == "selection":
            require(rows[0][1] == "-", "missing cell")
            rows[0][1] = "0"  # masked again before cut fractions
        x = np.array([r[n:] for r in rows], float).reshape(shape)
        require(np.isfinite(x) & (x >= 0), key+" range")
        data[key] = x
        return x

    def labelled(key, labels):
        return table(key, [(l,) for l in labels], (len(labels), -1))

    def repeated(key, labels):
        return table(key, [(p, a, l) for p, a in ACTIVE for l in labels], (21, len(labels), -1))

    def close(x, y, label, tol=1e-8):
        require(abs(x-y) <= tol, label)

    s = repeated("spectra", list(map(str, range(240))))
    close(s[:, :, :2], (np.arange(240)[:, None]+[0, 1])/20, "prompt edges")
    require(s[:, :14, 2:] == 0, "structural zeros")
    require(s[:, :, 2] % 1 == 0, "candidate integers")
    close(s[:, :, 3:].sum(1), 1, "template mass", 2e-7)
    repeated("rates", BG)
    ex = table("exposure", ACTIVE, (21, 4))
    require((ex[:, :3] > 0).all() and (ex[:, 1] <= ex[:, 0]).all(), "exposures")
    length = repeated("paths", [f"R{i}" for i in range(1, 7)])[:, :, 0]
    require(length > 0, "length")
    for d in range(8):
        close(np.ptp(length[DET == d], axis=0), 0, "fixed length")
    close(table("edges", [()]*27, (27,)), np.r_[.7, 1.3+.25*np.arange(25), 12], "edges")
    labelled("controls", CTRL)
    light = table("nonlinearity", [()]*458, (458, 6))
    close(light[:, 0], 1.022+.024*np.arange(458), "light grid")
    vessel = table("iav", [()]*240, (240, 240))
    close(vessel.sum(0), np.r_[np.zeros(20), np.ones(220)], "vessel mass", 2e-7)
    sel = labelled("selection", STAGES)
    require(sel[:, 0] % 1 == 0, "selection integers")
    require(np.diff(sel[1:, 0]) <= 0, "nested counts")
    close(sel[:, 1:5].sum(1), sel[:, 5], "components", .251)
    labelled("errors", ERR)
    require(labelled("inputs", PARAM)[:, 1:] > 0, "input errors")
    return data, hashes


def rebin(x):
    return x[:, 26:146].reshape(21, 12, 10, -1).sum(2)


def groups(h):
    x = h.reshape(*h.shape[:-2], 3, 3, -1)
    one, two, far = np.moveaxis(x, -2, 0)
    return np.concatenate([far, two], -2), np.concatenate([one+two, one], -2)


def ratios(h, w):
    f, n = groups(positive(h, "nonpositive hall yield"))
    a, b = groups(positive(w, "empty exposure"))
    return np.log((f/a)/(n/b)).reshape(*h.shape[:-2], 72)


def jacobian(y):
    f, n = groups(positive(y, "nonpositive hall yield"))
    a, b = groups(np.eye(9))
    return np.einsum("ijk,jl->ijkl", a[:, None, :]/f[:, :, None]-b[:, None, :]/n[:, :, None],
                     np.eye(12)).reshape(72, 108)


def observed(data, scenario):
    s = rebin(data["spectra"][:, :, 2:])
    days, accidental = data["exposure"][:, [1, 3]].T
    rate, err = (data["rates"]*days[:, None, None]).transpose(2, 0, 1)
    if scenario != "period_accidentals":
        rate[:, 0] = accidental
        err[:, 0] = accidental * data["controls"][6, 1]/100
    c = SUM @ s[:, :, 0]
    bg = SUM @ (s[:, :, 1:] @ rate[:, :, None]).squeeze(-1)
    j = jacobian(c-bg)
    v = (j*c.ravel()) @ j.T
    for i, labels in enumerate([DET, np.arange(21), np.zeros(21), HALL % 3, HALL % 3]):
        for group in np.unique(labels):
            shift = SUM @ (s[:, :, i+1]*(err[:, i]*(group == labels))[:, None])
            delta = -j @ shift.ravel()
            v += np.outer(delta, delta)
    return c, bg, v


def solar(a):
    return 4*.306*(1-.306)*((1+np.sqrt(1-a))/2)**2


def losses(x, m, family):
    u = 1.267*np.asarray(m)[..., None]*x
    if family == "O":
        return np.sin(u)**2
    if family == "M":
        return np.sin(np.minimum(u, np.pi/2))**2
    return np.minimum((2*u[..., None, :]/np.pi)**np.array(P)[:, None], 1.)


def grid(family):
    axes = [A, M] + ([P] if family == "P" else [])
    return np.stack(np.meshgrid(*axes, indexing="ij"), -1).reshape(-1, len(axes))


def response(res, scale, light, vessel):
    v = Z*light*scale
    sig = positive(np.sqrt(res[0]**2*v*v + res[1]**2*v + res[2]**2), "resolution")
    return np.diff(ndtr((EDGES[:, None]-v)/sig), axis=0) @ vessel[:, 20:]


def forward(data, scenario, cov):
    """Path axis in detector-period then core order. Pool paths before ratios."""
    length, emitted = data["paths"].transpose(2, 0, 1)
    weights = emitted*data["exposure"][:, 2, None]/length**2
    w = SUM @ weights.sum(1, keepdims=True)
    nominal, pct = data["controls"].T
    rel = pct/100
    res, eff, scale = nominal[:3], nominal[3], nominal[4]
    vessel = data["iav"]
    knots = data["nonlinearity"].T
    light, *pulls = [np.interp(Z, knots[0], k) for k in knots[1:]]
    if scenario == "identity_light":
        light, pulls = np.ones(240), []
    tau = {"scale_085": .85, "scale_150": 1.5}.get(scenario, 1.15)
    q = (E-1.806)**2*np.exp(-(E-1.806)/tau)
    x = length[:, :, None]/E
    phase = 1.267*.000076*x
    if phase.max() > np.pi/2:
        raise Undefined("slow loss fails monotonicity")
    slow = np.sin(phase)**2
    r = response(res, scale, light, vessel)
    factor = weights[:, :, None]*q*eff

    def integrate(loss):
        return SUM @ ((factor*loss).sum(1) @ r.T)

    full, slow_h = integrate(1), integrate(slow)
    models = {}
    for family in "OMP":
        # Vectorize over frequencies and powers separately for each path.
        fast = np.zeros((61*(4 if family == "P" else 1), 9, 12))
        for d, core in np.ndindex(length.shape):
            loss = losses(x[d, core], M, family).reshape(len(fast), -1)
            fast[:, HALL[d]] += (loss*factor[d, core]) @ r.T
        amp = A[:, None, None, None]
        h = full - amp*fast - solar(amp)*slow_h
        models[family] = ratios(h.reshape(-1, 9, 12), w)

    base = factor*(1-.1*losses(x, .0024, "O")-solar(.1)*slow)
    yields = base.sum(1) @ r.T

    def delta(fn):
        return (ratios(SUM @ fn(1), w)-ratios(SUM @ fn(-1), w))/2

    def add(shift):
        cov[:] += np.outer(shift, shift)

    scales = {s: base.sum(1) @ response(res, scale*(1+s*rel[4]), light, vessel).T for s in [1, -1]}
    for d in range(8):
        mask = (DET == d)[:, None]
        de = delta(lambda s: yields*(1+s*rel[3]*mask))
        ds = delta(lambda s: np.where(mask, scales[s], yields))
        add(de)
        add(ds)
        cov += .545*(np.outer(de, ds)+np.outer(ds, de))
    for k in range(6):
        core = base[:, k]
        add(delta(lambda s: yields+s*np.hypot(rel[5], .006)*(core @ r.T)))
        if scenario == "core_tilt":
            for period in range(3):
                tilt = (HALL//3 == period)[:, None]*((core*(E-4)*.01) @ r.T)
                add(delta(lambda s: yields+s*tilt))
    for i in range(3):
        add(delta(lambda s: base.sum(1) @ response(res*(1+s*np.eye(3)[i]*rel[i]), scale, light, vessel).T))
    for pull in pulls:
        add(delta(lambda s: base.sum(1) @ response(res, scale, light+s*(pull-light), vessel).T))
    tangent = vessel-np.diag(vessel.sum(0))
    add(delta(lambda s: base.sum(1) @ response(res, scale, light, vessel+s*.04*tangent).T))
    if scenario == "split_covariance":
        pid = np.arange(72)//12 % 3
        cov *= pid[:, None] == pid
    return models, w, phase.max(), tau


def distance(residual, covariance):
    l = np.linalg.cholesky(covariance)
    z = np.linalg.solve(l, residual.reshape(-1, len(l)).T)
    return (z*z).sum(0).reshape(residual.shape[:-1])


def train(y, model, v):
    chi = distance(y[..., None, :]-model, v)
    ll = -.5*chi
    return chi, ll-logsumexp(ll, axis=-1, keepdims=True)


def log_density(y, model, v, logw):
    norm = len(v)*np.log(2*np.pi)+np.linalg.slogdet(v)[1]
    return logsumexp(logw-.5*distance(y[..., None, :]-model, v), axis=-1)-.5*norm


def condition(y, model, v, t, u):
    k = np.linalg.solve(v[np.ix_(t, t)], v[np.ix_(t, u)]).T
    h = model[:, u]+(y[t]-model[:, t]) @ k.T
    d = v[np.ix_(u, u)]-k @ v[np.ix_(t, u)]
    return h, (d+d.T)/2


def predict(y, model, v, u, logw):
    h, d = condition(y, model, v, T, u)
    w = np.exp(logw)
    mean = w @ h
    g = d+((h-mean).T*w) @ (h-mean)
    dist = distance(y[u]-mean, g)
    rng = np.random.default_rng(11031)
    draws = h[rng.choice(len(h), size=4096, p=w)] + rng.standard_normal((4096, len(u))) @ np.linalg.cholesky(d).T
    p = (1+np.sum(distance(draws-mean, g) >= dist))/4097
    return dict(mean=mean, covariance=g, distance=dist, adequacy=p, poor=p <= .05,
                log_density=log_density(y[u], h, d, logw))


def contrast(y, v):
    return CONTRAST @ y, np.sqrt(np.diag(CONTRAST @ v @ CONTRAST.T))


def compare(data, scenario):
    c, bg, v = observed(data, scenario)
    models, w, max_phase, tau = forward(data, scenario, v)
    v = (v+v.T)/2
    if not np.isfinite(v).all():
        raise Undefined("nonfinite covariance")
    np.linalg.cholesky(v)
    y = ratios(c-bg, w)
    obs, error = contrast(y[U], v[np.ix_(U, U)])
    fits = {}
    for family, model in models.items():
        points = grid(family)
        chi, lw = train(y[T], model[:, T], v[np.ix_(T, T)])
        weights = np.exp(lw)
        end = weights @ ((points == points.min(0)) | (points == points.max(0)))
        primary = predict(y, model, v, U, lw)
        near = predict(y, model, v, NEAR, lw)
        mu, sd = contrast(primary["mean"], primary["covariance"])
        fits[family] = dict(parameters=list("Amp"[:points.shape[1]]), best=points[chi.argmin()],
                            train_chi2_min=chi.min(), train_mean=weights @ points,
                            endpoint_mass=end[:2], train_curve=weights @ model[:, T],
                            target=primary, diagnostic=near, contrasts=mu, contrast_sd=sd,
                            standardized_error=(obs-mu)/sd)
    adv = {block: {k: fits["O"][block]["log_density"]-fits[k][block]["log_density"]
                   for k in "MP"} for block in ("target", "diagnostic")}
    o = fits["O"]
    passes = {k: all(f[block]["adequacy"] > .05 for block in adv) for k, f in fits.items()}
    turnover = obs > 2*error
    support = dict(turnover=turnover.all(), positive=np.all(o["contrasts"] > 0),
                   beats_M=adv["target"]["M"] > 3, beats_P=adv["target"]["P"] > 3,
                   adequate=passes["O"])
    challenge = dict(first_expected=o["contrasts"][0] > 2*o["contrast_sd"][0],
                     deficit=o["standardized_error"][0] < -3, poor=o["target"]["adequacy"] < .01)
    winners = [k for k in "MP" if passes[k] and adv["target"][k] < -3]
    challenge["competitor"] = bool(winners)
    favoured = ["O"] if all(support.values()) else winners if all(challenge.values()) else []
    decision = "support" if "O" in favoured else "challenge" if favoured else "undecided"
    return dict(decision=decision, support_checks=support, challenge_checks=challenge,
                favoured=favoured, interior=[k for k in favoured if max(fits[k]["endpoint_mass"]) < .25],
                min_C=c.min(), small_count=c.min() < 25, max_slow_phase=max_phase,
                slow_monotone=True, spectrum_scale=tau, exposures=w[:, 0], y=y, V=v,
                observed_contrasts=obs, observed_sd=error, above_two_sd=turnover,
                ratio_turnover=turnover.all(), fits=fits, O_advantage=adv, candidates=c, backgrounds=bg)


def daya(data):
    cases = {}
    for name in SCENARIOS:
        try:
            cases[name] = compare(data, name)
        except (Undefined, np.linalg.LinAlgError, FloatingPointError) as e:
            cases[name] = dict(decision="undefined", reason=str(e))
    base = cases["baseline"]
    common = set("OMP")
    for run in cases.values():
        common.intersection_update(run.get("interior", []))
        if "fits" in run and "fits" in base:
            run["shift"] = dict(observed=run["observed_contrasts"]-base["observed_contrasts"],
                                observed_sd=run["observed_sd"]-base["observed_sd"])
            for k, f in run["fits"].items():
                ref = base["fits"][k]
                diff = {s: f[s]-ref[s] for s in ("train_mean", "train_chi2_min", "contrasts", "contrast_sd")}
                for block in ("target", "diagnostic"):
                    diff[block] = {s: f[block][s]-ref[block][s] for s in ("log_density", "adequacy", "mean")}
                    if k != "O":
                        diff[block]["O_advantage"] = run["O_advantage"][block][k]-base["O_advantage"][block][k]
                run["shift"][k] = diff
    robust = bool(common) and not any(r.get("small_count", True) for r in cases.values())
    verdict = ("robust "+base["decision"] if robust else "conditional "+base["decision"]
               if base["decision"] in ("support", "challenge") else base["decision"])
    return dict(verdict=verdict, consistent_interior=sorted(common), scenarios=cases,
                order="F/N 6,8,7 then hall 2/1 6,8,7. Twelve bins each, hall arrays period first",
                contrasts="first and 5.3–7.3 minus 2.3–3.3 MeV, log ratios, equal target weights",
                controls=dict(zip(CTRL, data["controls"])), control_units="nominal and percent sigma",
                design=dict(edges_MeV=EDGES, true_prompt_MeV=[1.025, 11.975, .05], offset=.782,
                            threshold=1.806, phase_factor=1.267, solar=[.306, .000076],
                            A=A, m_eV2=M, p=P, grid_prior="uniform by point",
                            derivative_O=[.1, .0024], yield_fraction=.006, vessel_fraction=.04,
                            efficiency_scale_corr=.545, tilt_per_MeV=.01, conditional_draws=4096, seed=11031,
                            power_and_yield="independent by core, shared over periods",
                            background="common AmC, fast and lithium by hall, accidentals by detector, alpha by deployment",
                            response="global resolution, light and vessel, efficiency and scale by detector",
                            thresholds=dict(score=3, adequacy=.05, poor_target=.01, turnover_sd=2,
                                            deficit_sd=3, min_count=25, max_endpoint=.25)))


GH_X, GH_W = roots_hermitenorm(80)
GH_W /= np.sqrt(2*np.pi)


def tails(n, mu, tau, law="gamma"):
    if tau == 0:
        dist = poisson(mu)
    elif mu <= 0:
        raise Undefined("positive mean required with nonzero systematic error")
    elif law == "gamma":
        dist = nbinom((mu/tau)**2, mu/(mu+tau**2))
    else:
        variance = np.log1p((tau/mu)**2)
        dist = poisson(np.exp(np.log(mu)-variance/2+np.sqrt(variance)*GH_X))

    def mix(x):
        return GH_W @ x if np.ndim(x) else x

    def quantile(p):
        lo, hi = -1, 1
        while mix(dist.cdf(hi)) < p:
            hi *= 2
        while hi-lo > 1:
            mid = (lo+hi)//2
            if mix(dist.cdf(mid)) < p:
                lo = mid
            else:
                hi = mid
        return hi

    upper, lower = mix(dist.sf(n-1)), mix(dist.cdf(n))
    return dict(mean=mu, sigma=tau, upper=upper, lower=lower, two_sided=min(1., 2*min(lower, upper)),
                interval95=[quantile(.025), quantile(.975)])


def transfer(r, j, d):
    phase = 1.267*.001*295/.6
    return (r/.1)*(j/.5)*(np.sin(phase*d)/np.sin(phase*2.4))**2


def cutflow(data):
    cuts = []
    previous = {}
    for label, row in zip(STAGES, data["selection"]):
        current = dict(zip(["observed"]+MC, row))
        if label == "fv":
            current["observed"] = None
        for key, value in current.items():
            prior = previous.get(key)
            status = "unavailable" if prior is None else "zero denominator" if prior == 0 else "defined"
            cuts.append(dict(stage=label, component=key, value=value,
                             fraction=value/prior if prior else None, denominator=status))
        previous = current
    return cuts


def t2k(data, cuts):
    last = data["selection"][-1]
    n, signal, a = int(last[0]), last[1], last[-1]
    inputs = data["inputs"]
    b, sigma = inputs[0, 0], max(inputs[0, 1:])
    positive(np.array([b, a]), "nonpositive reference total")
    nominal_pct, null_pct = data["errors"][-1]
    normal = a*nominal_pct/100
    no_near = np.linalg.norm(data["errors"][1:4], axis=0)/100
    cases = {}
    for key, sb, sa in [("baseline", sigma, normal), ("lognormal", sigma, normal),
                        ("no_near", b*no_near[1], a*no_near[0]),
                        ("correlated", sigma, signal*nominal_pct/100+sigma)]:
        law = "lognormal" if key == "lognormal" else "gamma"
        run = cases[key] = dict(null=tails(n, b, sb, law), nominal=tails(n, a, sa, law))
        run["shift"] = {h: {s: np.subtract(val, cases["baseline"][h][s]) for s, val in run[h].items()}
                        for h in ("null", "nominal")}
    p = [case["nominal"]["two_sided"] for case in cases.values()]
    bound = (b+sigma**2)/(b+sigma**2+(n-b)**2) if n > b else 1.
    points = [[x, x-low, x+high] for x, low, high in inputs[1:]]
    totals = [dict(r=r, j=j, d=d, total=a-signal+signal*transfer(r, j, d))
              for r, j, d in itertools.product(*points)]
    values = [entry["total"] for entry in totals]
    extrema = np.array([min(values), max(values)])
    alpha = (1-.6827)/2
    return dict(n=n, n_minus_b=n-b, n_minus_a=n-a, cuts=cuts,
                composition_events=dict(zip(MC, last[1:])), fractions=dict(zip(MC[:-1], last[1:-1]/a)),
                garwood68_27=[chi2.ppf(alpha, 2*n)/2 if n else 0, chi2.isf(alpha, 2*n+2)/2],
                null_sigma_pct=100*sigma/b, null_difference_pp=100*sigma/b-null_pct,
                errors_pct_nominal_null=dict(zip(ERR, data["errors"])), input_points=dict(zip(PARAM, inputs)),
                scenarios=cases, excess=all(case["null"]["upper"] < .01 for case in cases.values()),
                benchmark="agreement" if min(p) > .05 else "challenge" if max(p) < .01 else "ambiguous",
                cantelli=bound, guaranteed=bound < .01, thresholds=dict(excess=.01, agreement=.05, challenge=.01),
                transfer=dict(reference=[.1, .5, 2.4], km=295, GeV=.6, factor=1.267, mass_scale=.001,
                              central=values[0], extrema=extrema, n_minus_extrema=n-extrema, points=totals,
                              independent_prediction="Unavailable. Table I fixes normalization without joint transfer likelihood.",
                              overlap="PDG 2012 includes early Daya Bay. T2K disappearance shares beam periods, ND280 and detector inputs.",
                              scope="Peak vacuum sensitivity only, no coverage. No matter, phase, ordering or acceptance variation."))


def observations(path, base, cuts):
    keys = "type period group low_MeV high_MeV unit value background net sigma O M P stage component fraction denominator".split()
    with path.open("x", newline="") as out:
        writer = csv.DictWriter(out, keys, delimiter="\t", lineterminator="\n", restval="NA")
        writer.writeheader()
        if "fits" in base:
            curves = {}
            for k, f in base["fits"].items():
                curve = curves[k] = np.empty(72)
                curve[T], curve[U], curve[NEAR] = f["train_curve"], f["target"]["mean"], f["diagnostic"]["mean"]
            for row, p in enumerate(PER):
                for i, lo in enumerate(EDGES[:-1]):
                    info = dict(period=p, low_MeV=lo, high_MeV=EDGES[i+1])
                    for j in range(3):
                        h = 3*row+j
                        c, bg = base["candidates"][h, i], base["backgrounds"][h, i]
                        writer.writerow(dict(info, type="candidates", group=f"hall {j+1}", unit="events",
                                             value=int(c), background=bg, net=c-bg))
                    for j, label in enumerate(["F/N", "2/1"]):
                        index = 36*j+12*row+i
                        writer.writerow(dict(info, type="diagnostic" if j else "train" if p == 8 else "target",
                                             group=label, unit="log ratio", value=base["y"][index],
                                             sigma=np.sqrt(base["V"][index, index]),
                                             **{k: curve[index] for k, curve in curves.items()}))
        for cut in cuts:
            writer.writerow(dict({k: "NA" if v is None else v for k, v in cut.items()},
                                 type="T2K cut", unit="events"))


def figure(path, base):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"pdf.fonttype": 42, "font.size": 9, "axes.spines.top": False,
                         "axes.spines.right": False, "axes.linewidth": .65})
    fig = plt.figure(figsize=(7.1, 3.25))
    if "fits" not in base:
        fig.text(.5, .5, "Daya Bay comparison undefined\n"+base["reason"], ha="center")
    else:
        axes = fig.subplots(1, 2, sharey=True)
        fig.subplots_adjust(left=.125, right=.985, bottom=.22, top=.75, wspace=.1)
        fig.suptitle("Daya Bay   /   Far-to-near predictions from the eight-detector period", fontsize=11)
        x = EDGES[:-1]+.25
        for i, ax in enumerate(axes):
            idx = U[12*i:12*(i+1)]
            ax.grid(axis="y", color=".88", linewidth=.5)
            ax.set_axisbelow(True)
            ax.set_title(["Six detectors", "Seven detectors"][i], fontsize=10)
            ax.errorbar(x, base["y"][idx], np.sqrt(base["V"].diagonal()[idx]), fmt="o", ms=3.6,
                        color="#171717", mfc="white", capsize=2, lw=.9, zorder=5, label="Data ± 1σ")
            for k, label, style, color in zip("OMP", ["O  Oscillation", "M  Stopped dip", "P  Power plateau"],
                                               ["-", "--", ":"], ["#0072B2", "#C44E00", "#5C417B"]):
                ax.plot(x, base["fits"][k]["target"]["mean"][i*12:i*12+12], style, lw=1.65,
                        color=color, label=label)
            ax.set(xlim=(1.3, 7.3), xticks=range(2, 8))
        axes[0].set_ylabel("Log normalized far / near ratio")
        fig.supxlabel("Reconstructed prompt energy (MeV)", fontsize=10, y=.045)
        handles, labels = axes[0].get_legend_handles_labels()
        fig.legend(handles, labels, frameon=False, loc="upper center", bbox_to_anchor=(.5, .92),
                   ncol=4, handlelength=3.1, columnspacing=1.6)
    fig.savefig(path, metadata={"CreationDate": None})
    plt.close(fig)


def write_json(path, obj):
    path.write_text(json.dumps(obj, default=lambda x: x.tolist(), allow_nan=False, sort_keys=True,
                               indent=2, ensure_ascii=False)+"\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sealed_store", type=Path)
    parser.add_argument("output_payload", type=Path)
    args = parser.parse_args()
    data, hashes = read_tables(args.sealed_store)
    np.seterr(divide="raise", invalid="raise", over="raise")
    db = daya(data)
    cuts = cutflow(data)
    try:
        tk = t2k(data, cuts)
    except (Undefined, FloatingPointError) as e:
        tk = dict(decision="undefined", reason=str(e), cuts=cuts)
    root = args.output_payload/"results"
    (root/"figures").mkdir(parents=True)
    write_json(root/"analysis.json", dict(table_sha256=hashes, daya_bay=db, T2K=tk, exploratory=[]))
    base = db["scenarios"]["baseline"]
    observations(root/"observations.tsv", base, cuts)
    figure(root/"figures/test.pdf", base)


if __name__ == "__main__":
    main()
