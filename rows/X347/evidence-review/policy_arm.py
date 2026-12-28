"""Finding 2. Support of each policy arm, static and rule plans, in rows of positive weight. In sample and with five folds.
Arguments: any of arm, fold, demand, plans."""
import sys
from support import *
from cleverly.interventions import Stochastic
g = np.random.default_rng(3); N = 400
def pol(a): return Stochastic(lambda fr: np.tile([1 - a, a], (len(fr), 1)), "q", density_kind="known")
def frame_(wt, a=None, n2=N):
    aa = np.arange(n2) % 2 if a is None else a; w = (np.arange(n2) // 2) % 2
    y1 = 1. * ((np.arange(n2) // 2) % 5 == 0); y2 = np.maximum(y1, 1. * ((np.arange(n2) // 2) % 7 == 0))
    return pd.DataFrame(dict(W=w, A=aa, wt=wt, Y1=y1, Y2=y2))
def run(tag, d, regs, hz, model, y=("Y1", "Y2"), **kw):
    o = dict(kw)
    if model == "iter": o.update(survival_model="iterated_mean", targeting=None, pseudo_learner=LinearRegression())
    elif model == "mean": o.update(survival_model=None, targeting=None, pseudo_learner=LinearRegression())
    else: o.update(targeting=model)
    ref = list(regs)[-1]
    try:
        r = ltmle(regs, ref, hz, **o).fit(d, outcome=list(y) if len(y) > 1 else y[0], treatment="A", baseline=[c for c in ("W", "Z") if c in d], weights="wt")
        for k, v in table(r).items():
            if " vs " not in k and "[" in k: print(f"  {tag:40s} {model:9s} {k:26s} {v[0]:.5f} se {v[1]:.5f} ci {v[2]} {v[3]}")
    except Exception as x: print(f"  {tag:40s} {model:9s} {type(x).__name__}: {str(x)[:230]}")
A2 = np.arange(N) % 2
for model in ("iterative", "one_step", "iter"):
    if "arm" in sys.argv:
        d = frame_(1. * (A2 == 0))
        for a in (.1, .9): run(f"policy {a}, arm 1 weight 0", d, {"q": pol(a)}, [1, 2], model)
        run("policy .9, folds=5", d, {"q": pol(.9)}, [1], model, n_folds=5)
        run("policy .9 beside control", d, {"q": pol(.9), "ctl": 0}, [1], model)
        d2 = frame_(1. * (A2 == 0)); d2.loc[[1, 3, 5, 7, 9, 11], "wt"] = 1.; run("policy .9, six treated of weight 1", d2, {"q": pol(.9)}, [1], model)
    if "fold" in sys.argv:       # one treated unit of positive weight: some training complement has none
        d = frame_(1. * (A2 == 0)); d.loc[1, "wt"] = 1.
        run("one weighted treated, in sample", d, {"q": pol(.9)}, [1], model); run("one weighted treated, folds=5", d, {"q": pol(.9)}, [1], model, n_folds=5)
    if "demand" in sys.argv:     # only rows of weight 0 may draw arm 1, and only they took it
        lim = Stochastic(lambda fr: np.column_stack([1 - .5 * (np.asarray(fr["Z"]) == 0), .5 * (np.asarray(fr["Z"]) == 0)]), "q", density_kind="known")
        d = frame_(np.ones(N)); d["Z"] = np.arange(N) // 2 % 3; d.loc[d.Z == 0, "wt"] = 0.; d.loc[d.Z > 0, "A"] = 0
        run("arm 1 asked by weight-0 rows only", d, {"q": lim}, [1], model); run("the same rows removed", d[d.wt > 0].reset_index(drop=True), {"q": lim}, [1], model)
    if "plans" in sys.argv:      # static and rule
        d = frame_(1. * (A2 == 0)); run("static arm 1 weight 0", d, {"trt": 1, "ctl": 0}, [1], model); run("static, folds=5", d, {"trt": 1, "ctl": 0}, [1], model, n_folds=5)
        d = frame_(np.ones(N)); d.loc[(d.W == 1) & (d.A == 1), "wt"] = 0.; run("rule, treated followers weight 0", d, {"rule": rule}, [1], model)
        run("rule, those rows removed", d[d.wt > 0].reset_index(drop=True), {"rule": rule}, [1], model)
