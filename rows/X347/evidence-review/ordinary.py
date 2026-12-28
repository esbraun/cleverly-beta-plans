"""Ordinary weighted fits: random two-visit samples with subsampling weights, 30% of them 0. Writes every estimate and refusal to a file.
Usage: ordinary.py <out.pkl>. Compare the files of two checkouts with ordinary_compare.py.
"small" as a last argument: 24 rows and few treated."""
import sys, pickle
from support import *
from cleverly.interventions import Stochastic
q = Stochastic(lambda fr: np.tile([.4, .6], (len(fr), 1)), "q", density_kind="known")
plans = {"trt": 1, "ctl": 0, "rule": rule, "q": q}
out = {}
for size in ((24,) if "small" in sys.argv else (40, 200)):
    for s in range(30 if size < 200 else 8):
        g = np.random.default_rng([size, s]); w = g.integers(0, 2, size); a = (g.random(size) < (.08 if "small" in sys.argv else .3 + .3 * w)).astype(int)
        y1 = (g.random(size) < .25 + .1 * w - .1 * a) * 1.; y2 = np.maximum(y1, g.random(size) < .3)
        wt = np.where(g.random(size) < .3, 0., g.choice([1., 2.], size))
        d = pd.DataFrame(dict(W=w, X=g.normal(size=size).round(2), A=a, wt=wt, Y1=y1, Y2=y2))
        for rows, dd in (("kept", d), ("removed", d[d.wt > 0].reset_index(drop=True))):
            for m in ("hazard", "iterated_mean"):
                for folds in (1, 4):
                    kw = dict(survival_model=m, n_folds=folds, targeting="one_step" if m == "hazard" else None)
                    if m != "hazard": kw["pseudo_learner"] = LinearRegression()
                    try:
                        r = ltmle(plans, "ctl", [1, 2], **kw).fit(dd, outcome=["Y1", "Y2"], treatment="A", baseline=["W", "X"], weights="wt")
                        v = table(r)
                    except Exception as x: v = f"{type(x).__name__}: {str(x)[:150]}"
                    out[size, s, rows, m, folds] = v
pickle.dump(out, open(sys.argv[1], "wb"))
