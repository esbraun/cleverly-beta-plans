"""The laws of laws.md: a near copy whose lost direction carries the noise, against the same draw with a wider gap.

argv: out.json [law ...]"""
import sys, json, warnings, numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor as P
from scipy.special import expit
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer
from cleverly import effect_curves as ec
from cleverly import ReplicateDesign
from tests.unit.test_replicate_weights import _jk1
from tests.unit.test_score_silent_cells import assess
warnings.simplefilter("ignore")
SIZES = (3e-6, 3e-5, 1e-4, 3e-4, 1e-3, 3e-3)
NEAR, WIDE = 1e-10, 1e-3
LAWS = {"lognormal": 4000, "rare": 4000, "one arm": 4000, "cluster adds": 4000, "cluster cancels": 4000, "cross term": 4000, "weights": 4000,
    "rare events": 4000, "rare events, log ratio": 4000, "wrong regression": 20000, "in-sample forest": 4000, "replicate design": 4000, "missing": 4000, "smooth": 4000, "missing, wrong mechanism": 4000, "tiny cell": 4000, "heavy tails": 4000, "positive outcome, log ratio": 4000,
    "cluster adds, treated by cluster": 4000}

def design(x):
    """Every column with its product with the arm, and B squared, so the regression is right."""
    x = np.asarray(x, float); names = x[:, :-1]; a = x[:, -1:]
    return np.column_stack([names, names[:, :1]**2, a, a * names, a * names[:, :1]**2])

def signs(x):
    """Every column and its square, wherever B stands."""
    x = np.asarray(x, float); return np.column_stack([x, x**2])

def cells(rng, n, share=.5):
    """X uniform where B = 0, and X = 0 where B is a sign."""
    loud = rng.random(n) < share
    return np.where(loud, 0., rng.uniform(-1, 1, n)), np.where(loud, rng.choice([-1., 1.], n), 0.)

def draw(law, rng, n, size):
    """Columns X, B, A, Y, the means of the two arms, and the settings of the fit."""
    kw, g, wt, psu, seen = {}, .5, np.ones(n), np.arange(n) % 40, np.ones(n)
    x, b = cells(rng, n, {"rare": .01, "tiny cell": .002}.get(law, .5)); quiet = .01 if law in ("rare", "one arm", "smooth", "tiny cell") else .001
    noise = rng.normal(size=n); wide = lambda b: np.where(b != 0, 1., quiet)
    if law.startswith("cluster") or law in ("cross term", "replicate design"):
        m = 40 if law == "replicate design" else 400; unit = np.arange(n) % m; psu = unit
        X, B = cells(rng, m); x, b = X[unit], B[unit]; noise = .8 * rng.normal(size=m)[unit] + .6 * noise
        if law == "cluster cancels": b = b * np.where(np.arange(n) // m % 2, 1., -1.)
        if law == "cross term":
            # In a loud unit half of the rows carry B = 1 and the others X = -size.
            half = np.arange(n) // m % 2 == 1; loud = B[unit] != 0
            x, b = np.where(loud & ~half, -size, x), np.where(loud & half, 1., 0.)
        if law != "replicate design": kw["cluster"] = "psu"
    if law == "smooth": x = rng.uniform(-1, 1, n); b = np.cos(8 * np.pi * x) * np.exp(-(20 * x)**2); wide = lambda b: quiet + np.abs(b)
    if law == "lognormal": v = 1.5; noise = (np.exp(v * noise) - np.exp(v**2 / 2)) / np.sqrt((np.exp(v**2) - 1) * np.exp(v**2))
    if law == "heavy tails": noise = rng.standard_t(2.5, n) / 5**.5
    if law == "weights": wt = np.exp(rng.normal(size=n)) * np.where(b != 0, 20., 1.); kw["weights"] = "wt"
    if law == "one arm": g = np.where(b != 0, .1, .5)
    a = (rng.random(n) < g) * 1
    if law in ("cross term", "cluster adds, treated by cluster"): a = (rng.random(m) < .5)[unit] * 1
    if law.startswith("rare events"):
        t, r = np.where(b != 0, .5, .002), np.where(b != 0, .4, .002); y = rng.binomial(1, np.where(a == 1, t, r)) * 1.
        learner = LogisticRegression(C=1e6, max_iter=1000)
    else:
        t, r = .1 * x + .15 + .05 * b, 0 * x
        if law == "wrong regression": t = t + .02 * b**2 + .05 * b
        width = wide(b) if law != "one arm" else np.where(a == 1, wide(b), quiet)
        if law == "cross term": width = np.where(loud, 1., quiet)
        y = np.where(a == 1, t, r) + width * noise; learner = LinearRegression()
    if law.startswith("positive"):
        t, r = 1.5 + .1 * x + .3 * (b != 0), np.ones(n); k = np.where(b != 0, 2., 1e4)
        y = np.where(a == 1, t, r) * rng.gamma(k) / k
    fit = make_pipeline(FunctionTransformer(design), learner)
    if law == "wrong regression": fit = LinearRegression()
    if law == "in-sample forest": fit = RandomForestRegressor(60, min_samples_leaf=1, random_state=0, n_jobs=1)
    d = pd.DataFrame(dict(Y=y, A=a, W=b, X=x, psu=psu, wt=wt))
    if law.startswith("missing"):
        d["seen"] = (rng.random(n) < np.where(b != 0, .1, .9)) * 1; d.loc[d.seen == 0, "Y"] = np.nan
        kw |= {"missingness": "seen", "missingness_learner": make_pipeline(FunctionTransformer(design if "wrong" in law else signs), LogisticRegression(C=1e6))}
    if law == "replicate design":
        cols = pd.DataFrame(_jk1(psu), columns=[f"r{j}" for j in range(40)]); d = pd.concat([d, cols], axis=1)
        kw |= {"weights": "wt", "replicates": ReplicateDesign(tuple(cols), "JK1")}
    if law == "one arm": kw["treatment_learner"] = make_pipeline(FunctionTransformer(lambda x: np.asarray(x, float)[:, :1]**2), LogisticRegression(C=1e6))
    kw |= {"outcome_learner": fit, "cross_fit": law != "in-sample forest", "scale": "log_ratio" if law.endswith("log ratio") else "difference"}
    if kw["cross_fit"]: kw["n_folds"] = 3
    if not law.startswith("rare events"): kw["q_bounds"] = (0., 60.) if law.startswith("positive") else (-1e3, 1e3) if law == "heavy tails" else (-60., 60.)
    return d, x, b, t, r, kw

def limit(law, size, scale):
    """The estimand over eps, as eps goes to 0."""
    v = []
    for k in range(20):
        _, x, b, t, r, _ = draw(law, np.random.default_rng(9000 + k), 100000, size); s = .15 + .25 * x; h = x + size * b
        w = np.where(b != 0, 20., 1.) if law == "weights" else np.ones(x.size)
        v.append(np.average(2 * h * (t - r - s) if scale == "difference" else h * (t * expit(-s) - r * expit(s)), weights=w))
    return float(np.mean(v))

SEEN = []; lost = ec._pair_lost
ec._pair_lost = lambda *a: SEEN.append(lost(*a)) or SEEN[-1]
def one(job):
    law, size, i = job; n = LAWS[law]; out = []
    d, x, b, t, r, kw = draw(law, np.random.default_rng([2000 + i, list(LAWS).index(law)]), n, size); s = .15 + .25 * x
    calls, fn = [], ec.score_assessment
    ec.score_assessment = lambda *a, **k: calls.append((a, k)) or (_ for _ in ()).throw(KeyError("held"))
    try: assess(d.assign(S=s, Z=s + WIDE * (x + size * b)).drop(columns="X"), **kw)
    except KeyError as e:
        if "held" not in str(e): raise
    finally: ec.score_assessment = fn
    (fit, data, _), k = calls[0]
    for eps in (NEAR, WIDE):
        SEEN.clear()
        try: a = fn(fit, data, {"S": s, "Z": s + eps * (x + size * b)}, **k)
        except ec.DataError as err: out.append([None, None, 0, *(SEEN[-1] if SEEN else (None, None)), str(err)[:60]]); continue
        e = list(a.rows())[-1][-1]; shift = eps * np.average((x + size * b)**2, weights=d.wt) if kw["scale"] == "difference" else 0.
        out.append([e.psi / eps + shift, e.plugin_std_error / eps, a.span["rank"], *(SEEN[-1] if SEEN else (0., 0.)), a.status])
    return [law, size, i, *out]

if __name__ == "__main__":
    names = sys.argv[2:] or list(LAWS)
    with P(4) as p:
        truth = dict(zip([(l, s) for l in names for s in SIZES], p.map(limit, *zip(*[(l, s, "log_ratio" if l.endswith("log ratio") else "difference") for l in names for s in SIZES]))))
        R = list(p.map(one, [(l, s, i) for l in names for s in SIZES for i in range(15 if LAWS[l] > 4000 else 40)], chunksize=2))
    json.dump([R, [[*k, v] for k, v in truth.items()]], open(sys.argv[1], "w"))
    base, rows = {}, []
    for law, size, i, near, wide in R:
        full = None not in wide[:2] and wide[2] >= 3; row = dict(law=law, size=size, fits=1, no_control=not full, refused=near[0] is None and "too close" in near[5], other=near[0] is None and "too close" not in near[5])
        row |= dict(delta=near[3], tau=near[4])
        if full and near[0] is not None:
            v = truth[law, size]; hit = [abs(q[0] - v) <= 1.96 * q[1] for q in (near, wide)]; at = ((near[0] - wide[0]) / wide[1], near[1] / wide[1])
            if size == SIZES[0]: base[law, i] = *at, wide[2], near[0]
            row |= dict(kept=1, cover=hit[0], control=hit[1])
            if (law, i) in base:
                was = base[law, i]; same = was[2] == wide[2]; row |= dict(at_0=abs(was[0]), other_control=not same)
                row |= dict(point=abs(at[0] - was[0]), error=abs(at[1] - was[1])) if same else dict(own=abs(near[0] - was[3]) / wide[1])
        rows.append(row)
    T = pd.DataFrame(rows)
    for c in ("kept", "other_control", "own", "at_0", "point", "error", "cover", "control"): T[c] = T.get(c, pd.Series(np.nan, T.index)).astype(float)
    g = T.groupby(["law", "size"], sort=False).agg(fits=("fits", "sum"), no_control=("no_control", "sum"), other=("other", "sum"), refused=("refused", "sum"), kept=("kept", "sum"), delta=("delta", "median"),
        tau_min=("tau", "min"), tau_max=("tau", "max"), at_0=("at_0", "max"), point=("point", "max"), error=("error", "max"), cover=("cover", "mean"), control=("control", "mean"))
    print(g.to_string(float_format=lambda v: "%.3g" % v))
    K = T[(T.kept == 1) & (T["size"] > SIZES[0])]; print("kept with a lost part", len(K), "without a fit at the smallest size:", int(K.at_0.isna().sum()), "| another control:", int(K.other_control.fillna(0).sum()), "own move at most %.4f" % K.own.max(), "| (a) beyond .04:", int((K.point > .04).sum()), "beyond .10:", int((K.point > .1).sum()), "largest %.3f" % K.point.max(),
        "| (b) beyond .03:", int((K.error > .03).sum()), "beyond .05:", int((K.error > .05).sum()), "largest %.3f" % K.error.max())
    c = K.groupby("law").agg(kept=("kept", "sum"), cover=("cover", "mean"), control=("control", "mean")); print(c.to_string(float_format=lambda v: "%.3f" % v))
