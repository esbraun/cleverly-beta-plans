"""A one-sided observed bound: per fold, each side of the observed training range is used
only if some training row's image b_k(a) falls beyond it (so the stack can learn it).  Compared
with shipped and parent on: the W11b held-out maximum (law G), law T undeclared, the
exponential dose, laws G, S and Gneg ratio RMSE."""
import sys, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import cleverly.interventions.policy as pm
from tests.unit import test_classifier_policy_steps as t
from tests import mtp_density_tails_law as law
from cleverly.data import CausalData
from cleverly.interventions import Shift
from cleverly.interventions.policy import PolicySet
from cleverly.learners.crossfit import make_folds
REAL = pm._policy_steps
INF = np.inf
def make(kind):
    def build(b, frame, n, bounds, observed):
        if bounds is not None or kind == "shipped": return REAL(b, frame, n, bounds, observed)
        nat = np.asarray(observed, float); cache = {}
        def steps(dose, rows, fold, train):
            key = (fold, train.size, int(train[0]) if train.size else -1)
            if key not in cache:
                lo, hi = nat[train].min(), nat[train].max()
                if kind == "onesided":
                    full = lambda bd: REAL(b, frame, n, bd, observed)(nat[train], train, fold, train)
                    base = full((np.full(n, -INF), np.full(n, INF)))
                    lo = lo if not np.array_equal(full((np.full(n, lo), np.full(n, INF))), base) else -INF
                    hi = hi if not np.array_equal(full((np.full(n, -INF), np.full(n, hi))), base) else INF
                cache[key] = REAL(b, frame, n, (np.full(n, lo), np.full(n, hi)), observed)
            return cache[key](dose, rows, fold, train)
        return steps
    return build
def run(kind, data, pol, learner=None):
    pm._policy_steps = make(kind)
    try:
        return PolicySet.evaluate_by_classifier((pol,), data, learner or t.Logit(), make_folds(data.n, 5, random_state=0)).ratio[:, 0]
    finally:
        pm._policy_steps = REAL
K = ("shipped", "parent", "onesided")
# W11b witness
for k in K:
    vals = []
    for d in range(5):
        pm._policy_steps = make(k)
        try: vals.append(round(t._held_out_maximum(d)[0] / t._held_out_maximum(d)[1], 3))
        finally: pm._policy_steps = REAL
    print("W11b r_n/r0", k, vals, flush=True)
def cd(frame, cov=("W1", "W2")):
    return CausalData.from_frame(frame, outcome="Y", treatment="A", covariates=list(cov), treatment_kind="continuous")
for case, pol, shift in (("G", Shift(1.0, cap=None), 1.0), ("Gneg", Shift(-1.0, cap=None), -1.0), ("T_und", Shift(1.0, cap=law.HIGH), None), ("S", Shift(1.0, cap=None), 1.0)):
    name = {"Gneg": "G", "T_und": "T"}.get(case, case)
    res = {k: [] for k in K}
    for d in range(10):
        frame = law.draw(name, 2000, 555000 + d); w1, w2, a, _ = law.columns(frame)
        r0 = law.r0("T", a, w1, w2) if case == "T_und" else law.pdf(name, a - shift, w1, w2) / law.pdf(name, a, w1, w2)
        for k in K: res[k].append(float(np.sqrt(np.mean((run(k, cd(frame), pol) - r0) ** 2))))
    print(case, "  ".join(f"{k} med {np.median(v):.4f} mean {np.mean(v):.4f}" for k, v in res.items()), flush=True)
res = {k: [] for k in K}
for d in range(10):
    rng = np.random.default_rng(d); n = 2000
    w = rng.uniform(0, 1, n); rate = 1 + 0.5 * w; a = rng.exponential(1 / rate)
    frame = pd.DataFrame({"W": w, "A": a, "Y": rng.normal(a + w)})
    r0 = np.where(a >= 0.5, np.exp(rate * 0.5), 0.0)
    for k in K: res[k].append(float(np.sqrt(np.mean((run(k, cd(frame, ("W",)), Shift(0.5, cap=None)) - r0) ** 2))))
print("Exp", "  ".join(f"{k} med {np.median(v):.4f} mean {np.mean(v):.4f}" for k, v in res.items()), flush=True)
