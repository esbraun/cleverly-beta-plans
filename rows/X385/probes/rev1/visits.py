"""Levels at the last decision, or at every decision?  usage: visits.py KIND VISITS N DRAWS
early: visit 1 treats W > .7, every later visit treats all; huge cost in the visit-1 level.
yn: a rule that treats when L_t > .5 at each visit; yes/no outcome with risk .1 to .2."""
import sys, warnings
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import proto
from cleverly.longitudinal import LTMLE, DynamicRegimen
from sklearn.linear_model import LinearRegression as Lin, LogisticRegression as Log
kind, T, n, B = sys.argv[1], *map(int, sys.argv[2:5])
out = []
for s in range(B):
    g = np.random.default_rng(s); w = g.uniform(size=n)
    l = g.normal(size=(n, T)); f = pd.DataFrame(dict(W=w)); ok = np.ones(n, bool)
    want = [(w > .7) * 1] + [np.ones(n, int)] * (T - 1) if kind == "early" else [(l[:, t] > .5) * 1 for t in range(T)]
    A = [np.where(g.uniform(size=n) < .7, d, 1 - d) for d in want]
    for t in range(T): f[f"L{t+1}"] = l[:, t]; f[f"A{t+1}"] = A[t]
    hot = np.all([a == d for a, d in zip(A, want)], axis=0)
    if kind == "early":
        f["Y"] = np.where(A[0] == 1, 1000.0 * g.binomial(1, .01, n), g.gamma(2, 2.5, n).round(2)); truth = .3 * 10 + .7 * 5
        if np.ptp(f.Y[hot & (A[0] == 1)]): continue
    else: f["Y"] = g.binomial(1, .1 + .1 * w, n) * 1.0; truth = .15
    pre = lambda k: (lambda h: (h[f"L{k}"] > .5).astype(float))
    nodes = (lambda h: (h["W"] > .7).astype(float), *[1] * (T - 1)) if kind == "early" else tuple(pre(t + 1) for t in range(T))
    r = LTMLE({"rule": DynamicRegimen("rule", nodes, rule_kind="known")}, outcome_learner=Lin(), treatment_learner=Log(), n_folds=1, random_state=0,
        **({"q_bounds": (-1.0, 3000.0)} if kind == "early" else {})).fit(f, outcome="Y", treatment=[f"A{t+1}" for t in range(T)], baseline=["W"], time_varying=[[f"L{t+1}"] for t in range(T)])
    e = r.estimate; fit = next(iter(r.fits.values()))
    out.append((bool(proto.constant_levels(r.data, fit, True)), bool(proto.constant_levels(r.data, fit)), e.supplies_inference, abs(e.psi - truth) <= 1.96 * e.plugin_std_error))
o = np.array(out, float); every = o[o[:, 1] > 0]
print(sys.argv[1:], "draws", len(o), "flagged at the last visit, at every visit, shown today, covers:", o.mean(0).round(3), "covers when flagged", every[:, 3].mean().round(3) if len(every) else None)
