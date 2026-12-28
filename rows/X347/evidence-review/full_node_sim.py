"""B1 and B2: how often a node of the followers is full by chance, and what each setting then reports.

full_node_sim.py <mode off|drop> <case 0|1|2> <first seed> <samples>. 400 rows, rule A = W, visits 1 and 2.
case 0: 95% of the survivors of visit 1 are censored, so about nine followers decide visit 2 (event risk .1, then .8).
case 1: event risk .95, then .8, with visit 2 bounded by [0, .9], the projection on and a tree learner.
case 2: event risk .97, then .4, with visit 2 bounded by [0, .6], the projection on and a logistic learner without the interaction."""
import os, sys
from helpers import *
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier

mode, bounded, s0, reps = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
os.environ["X347"] = mode
h1, h2 = ((.1, .8), (.95, .8), (.97, .4))[bounded]
truth = {1: h1, 2: 1 - (1 - h1) * (1 - h2)}
for s in range(s0, s0 + reps):
    g = np.random.default_rng(s); n = 400; w = np.repeat([0, 1], n // 2); a = g.integers(0, 2, n); f = a == w
    e1 = g.random(n) < np.where(f, h1, .2); c2 = np.where(e1, 1, g.random(n) >= (0 if bounded else .95)).astype(int)
    e2 = ~e1 & (c2 == 1) & (g.random(n) < np.where(f, h2, .3)); left = f & ~e1 & (c2 == 1)
    if not left.any() or not e2[left].all(): continue
    y2 = np.where(c2 == 1, (e1 | e2).astype(float), np.nan)
    d = pd.DataFrame(dict(W=w, A=a, C1=1, C2=c2, Y1=e1.astype(float), Y2=y2))
    k = dict(node_bounds={2: (0., (.9, .9, .6)[bounded])}, isotonic=True) if bounded else {}
    fx = {} if bounded else dict(censoring=["C1", "C2"]); k.update({} if bounded else dict(censoring_learner=DecisionTreeClassifier(max_depth=1)))
    try: r = ltmle({"rule": rule}, "rule", [1, 2], learner=LogisticRegression() if bounded == 2 else DecisionTreeClassifier(max_depth=3, min_samples_leaf=5), **k).fit(d, outcome=["Y1", "Y2"], treatment="A", baseline=["W"], **fx)
    except Exception as x: print(s, type(x).__name__, str(x)[:150], flush=True); continue
    alone = float(e1[f].mean())
    t = table(r); out = [s, int(left.sum())]
    for v in (1, 2):
        p, se, ci, st = t[f"risk_regimen[rule @ t={v}]"]
        out += [round(p, 5), round(se, 5), "-" if ci is None else int(ci[0] <= truth[v] <= ci[1]), st]
    print(*out, [bool(x.hazard.converged) for x in r.fits.values()], "moved %.3f SE" % ((out[2] - alone * 1.0) / max(out[3], 1e-9)) if bounded else "", flush=True)
