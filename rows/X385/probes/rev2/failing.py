"""The review's failing draws under the prototype of rev 2, one draw or a few of each.  usage: failing.py"""
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, proto
from cleverly.interventions import Incremental, ModifiedPolicy, Shift, Stochastic
from cleverly.learners import GLM
from cleverly.longitudinal import IPSI, LTMLE, DynamicRegimen, LongitudinalData, SequentialGComputation
from sklearn.linear_model import LinearRegression as Lin, LogisticRegression as Log
proto.install()
L = dict(outcome_learner=Lin(), treatment_learner=Log(), n_folds=1, random_state=0)
say = lambda tag, r, names=None: print(f"{tag:46s}", {k: e.supplies_inference for k, e in r.estimates.items() if not names or k in names})
# Blocker 1: a natural visit beside a changed one, both orders; and the wholly natural plan.
n, got, nat = 400, [0, 0, 0], []
for s in range(300):
    g = np.random.default_rng(32100 + s); a, b = g.integers(2, size=(2, n))
    y = np.where(b, 1000 * g.binomial(1, .01, n), g.gamma(2, 2.5, n))
    if np.ptp(y[b == 1]): continue
    f = pd.DataFrame(dict(W=g.normal(size=n), A=a, B=b, Y=y)); got[2] += 1
    for order in (0, 1):
        plan, t = (1, Shift(0., cap=None))[::1 - 2 * order], list("AB")[::1 - 2 * order]
        r = LTMLE({"r": DynamicRegimen("r", plan)}, q_bounds=(-1, 3000), **L).fit(f, outcome="Y", treatment=t, baseline=["W"], time_varying=[[], []])
        got[order] += r.estimate.supplies_inference
    nat.append(abs(y.mean() - 7.5) <= 1.96 * y.std() / 20)
print("natural visit: shown in each order, of", got, "| the plain sample mean covers", sum(nat), "of", len(nat))
# Blocker 3: the stacked regression.
a, w = np.repeat([[0, 0], [0, 1], [1, 0], [1, 1]], [150, 50, 50, 150], axis=0).T
p = Stochastic(lambda h: np.tile([.75, .25], (len(h["W"]), 1)), "s", density_kind="known"); shown = total = extra = 0
for s in range(3200, 3800):
    g = np.random.default_rng(s); y = np.where(a * w, 1000 * g.binomial(1, .01, 400), g.uniform(9, 11, 400)); flat = np.ptp(y[a * w == 1]) == 0
    if not flat and s > 3260: continue
    r = SequentialGComputation({"s": DynamicRegimen("s", (p,))}, outcome_learner=GLM(family="gaussian"), q_bounds=(-100, 2000), random_state=0).fit(
        pd.DataFrame(dict(A=a, W=w, Y=y)), outcome="Y", treatment=["A"], baseline=["W"], time_varying=[[]])
    total += flat; shown += flat and r.estimate.supplies_inference; extra += not flat and not r.estimate.supplies_inference
print("stacked regression: constant draws", total, "shown", shown, "| varying draws withheld", extra)
# Major 1: a separable fit is judged by its own builder.
from tests.unit.test_separable_effects_law import _fit, _law, _name
l = _law()
for arm, col in ((None, None), (0, "R3"), (1, "R3"), (0, "D3"), (1, "D3")):
    f = l.frame().sample(frac=1, random_state=91)
    if col and col in f: f.loc[(f.A == arm) & f[col].notna(), col] = 0.
    elif col: print("columns", list(f.columns)); continue
    try: say(f"separable, arm {arm} without {col}", _fit(LongitudinalData.from_frame(f, **l.fit_columns())), [_name("sep", "relapse", 3)])
    except Exception as x: print(arm, col, type(x).__name__, str(x)[:120])
# Major 2: identity policies.
g = np.random.default_rng(87); a = g.integers(2, size=500)
f = pd.DataFrame(dict(W=g.random(500), A=a, Y=np.where(a, 0., g.normal(size=500))))
Q = dict(q_bounds=(-6, 6), **L); spec = dict(outcome="Y", treatment=["A"], baseline=["W"], time_varying=[[]])
for name, m in (("identity policy", lambda a, h: a), ("swap policy", lambda a, h: 1 - a)):
    say(name, LTMLE({"p": ModifiedPolicy("p", apply=m, policy_kind="known")}, **Q).fit(f, **spec))
say("tilts 1 and 2", IPSI({"obs": Incremental(1.), "up": Incremental(2.)}, reference="obs", **Q).fit(f, **spec))
# Minor 1: a whole node at visit 1 does not excuse a level at visit 2.
n = 700; g = np.random.default_rng(141); w = g.random(n); a = g.integers(2, size=n); on = (a == 1) & (w > .7)
f = pd.DataFrame(dict(W=w, A=a, Y1=np.zeros(n), Y2=np.where(on, 0., g.binomial(1, .25, n))))
r = LTMLE({"r": DynamicRegimen("r", (lambda h: 1. * (h["W"] > .7),), rule_kind="known")}, n_folds=1, random_state=0, survival_model="hazard",
    outcome_learner=Log(), treatment_learner=Log()).fit(f, outcome=["Y1", "Y2"], treatment="A", baseline=["W"], time_varying=[[], []])
say("no event at visit 1, a level at visit 2", r)
