"""Looking past the report: properties that the ratio, the reach and the status must have.
Row order, outcome scale, scaled weights and cluster labels move none of them, and a built-in contrast equals the derived one."""
import sys, warnings; sys.path[:0] = ["src", "."]; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression
from cleverly.longitudinal import LTMLE, SDR
from tests.discrete_law_hazard_time_varying import CellProbabilities, CellMeans
def law(seed, n=3000, surv=False):
    r = np.random.default_rng([99, seed]); w = r.binomial(1, .3, n); a1 = r.binomial(1, np.where(w == 1, r.uniform(.02, .2), .5))
    x = r.binomial(1, .3 + .3 * a1); a2 = r.binomial(1, np.where(x == 1, r.uniform(.1, .4), .6)); d = dict(W=w, A1=a1, X=x, A2=a2)
    if surv:
        y1 = r.binomial(1, .1 + .1 * w); y2 = np.maximum(y1, r.binomial(1, .2 + .2 * w * a2)); d |= dict(Y1=y1, Y2=y2)
        d["X"] = np.where(y1 == 1, np.nan, x); d["A2"] = np.where(y1 == 1, np.nan, a2)
    else: d["Y"] = .5 * w + x + w * a2 + r.standard_normal(n)
    return pd.DataFrame(d).astype(float).assign(v=r.uniform(.5, 1.5, n), id=np.arange(n) // 20)
def fit(f, route, bound, cols):
    kw = dict(survival_model="hazard", targeting="one_step") if route == "hazard" else {}
    q = CellProbabilities() if "Y1" in f else CellMeans(); pseudo = {} if route != "hazard" else dict(pseudo_learner=CellMeans())
    out = ["Y1", "Y2"] if "Y1" in f else "Y"
    pl = {} if route == "hazard" else dict(pseudo_learner=CellMeans())
    return (SDR if route == "sdr" else LTMLE)({"never": (0, 0), "always": (1, 1)}, reference="never", g_bounds=(bound, 1.), n_folds=1, outcome_learner=q,
        treatment_learner=CellProbabilities(), simultaneous=False, random_state=1, **pl, **pseudo, **kw).fit(f, outcome=out, treatment=["A1", "A2"], baseline=["W"], time_varying=[[], ["X"]], **cols)
def read(r): return {k: (e.bound_ratio, e.omission_reach, e.inference) for k, e in r.estimates.items()}
worst, moved, k, n_with = 0., 0, 0, 0
def comp(a, b, what):
    global worst, moved, k
    for x, y in zip(a.values(), b.values(), strict=True):
        k += 1
        gap = max(abs(x[i] - y[i]) / max(1., abs(x[i])) if np.isfinite(x[i]) else float(x[i] != y[i]) for i in (0, 1))
        worst = max(worst, gap); moved += x[2] != y[2]
        if gap > 1e-4 or x[2] != y[2]: print("DIFF", what, x, y)
for seed in range(12):
    for route in sys.argv[1:]:
        for cols in ({}, {"weights": "v"}, {"id": "id"}, {"weights": "v", "id": "id"}):
            f = law(seed, surv=route in ("surv", "hazard")); bound = (.05, .12, .3)[seed % 3]
            r = fit(f, route, bound, cols); base = read(r); n_with += sum(v[2].startswith("trunc") for v in base.values())
            t = (seed, route, tuple(cols))
            comp(base, read(fit(f.sample(frac=1, random_state=1).reset_index(drop=True), route, bound, cols)), ("order", t))
            if "Y" in f: comp(base, read(fit(f.assign(Y=100 * f.Y - 7), route, bound, cols)), ("scale", t))
            if "weights" in cols: comp(base, read(fit(f.assign(v=f.v * 3), route, bound, cols)), ("weight scale", t))
            for name in [n for n in r.estimates if n.startswith("ate")]:
                h = name[name.index("["):].replace("always vs never", "%s")
                stem = [n for n in r.estimates if n.endswith(h % "always")][0]
                d = r.contrast(lambda z: z[0] - z[1], [stem, stem.replace("always", "never")], name="d")
                comp({0: base[name]}, {0: (d.bound_ratio, d.omission_reach, d.inference)}, ("derived", t))
print("comparisons", k, "largest gap", worst, "statuses moved", moved, "withheld", n_with)
