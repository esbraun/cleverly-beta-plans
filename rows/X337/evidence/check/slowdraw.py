"""Why does one DR-TMLE cell move?  One draw law of the study projection-methods, n = 64,000.

usage: slowdraw.py ROOT DRAWS

Fits the same draw with the floor at .0005 and at the rule's pair in the outcome fits, in the
mechanism fits, and in both.  Prints the shift in SE, the rounds, and what was clipped.
"""
import os, sys, warnings
root, draws = sys.argv[1], int(sys.argv[2])
sys.path.insert(0, root); os.chdir(root); warnings.simplefilter("ignore")
os.environ["OMP_NUM_THREADS"] = os.environ["OPENBLAS_NUM_THREADS"] = "1"
import numpy as np
from tests.studies import projection_methods as pm
from cleverly.fluctuation import iterative as I
import cleverly.estimators.targeting

inner, S = I.solve_fluctuation, dict(kind="", pair=(5e-4, 5e-4), mode="none", log=[], calls=0)

def rule(y):
    s = y.sum(); e = s * s / (y * y).sum()
    return min(5e-4, s / len(y) / (np.sqrt(e) * max(1, np.log(e))))

def shrink(p, alpha):
    a = np.asarray(p, float); use = S["mode"] in ("both", S["kind"])
    lo, hi = S["pair"] if use else (1 - alpha, 1 - alpha)
    if S["kind"]:
        out = (a < lo) | (a > 1 - hi)
        if out.any(): S["log"].append((S["calls"], S["kind"], int(out.sum()), float(a.min()), float(1 - a.max())))
    return np.clip(a, lo, 1 - hi)

def solve(outcome, initial, submodel, weights, observed=None, **kw):
    y = np.asarray(outcome, float).ravel(); a = S["A"]; S["calls"] += 1
    S["kind"] = "g" if y.size != a.size or np.array_equal(y, a) or np.array_equal(y, 1 - a) else "Q"
    groups = [y] if S["kind"] == "g" else [y[a == 1], y[a == 0]]
    S["pair"] = (min(map(rule, groups)), min(rule(1 - g) for g in groups))
    try: return inner(outcome, initial, submodel, weights, observed, **kw)
    finally: S["kind"] = ""

I.shrink_probabilities = shrink
for mod in list(sys.modules.values()):
    if getattr(mod, "__name__", "").startswith("cleverly"):
        for k, v in list(vars(mod).items()):
            if v is inner: setattr(mod, k, solve)
group = pm.GROUP_BY_LABEL["dr_slow_64k"]
for seed in range(draws):
    frame, _ = pm.draw_from_seed("dr_slow_64k", 64000, 9000 + seed); S["A"] = frame["A"].to_numpy(float); base = None
    for mode in ("none", "Q", "g", "both"):
        S.update(mode=mode, log=[], calls=0)
        r = pm.fit(group, frame, 1); e = [r.estimates[group.name(t)] for t in group.terms]
        est = np.array([x.estimate if hasattr(x, "estimate") else x.psi for x in e]); se = np.array([x.plugin_std_error for x in e])
        base = base or (est, se)
        L = S["log"]
        print(seed, mode, "shift/SE", np.round((est - base[0]) / base[1], 4), "solves", S["calls"], "clips Q", sum(x[1] == "Q" for x in L), "g", sum(x[1] == "g" for x in L), "first", L[:1], "worst", (min([x[3] for x in L], default=1), min([x[4] for x in L], default=1), max([x[2] for x in L], default=0)), flush=True)
