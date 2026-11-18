"""A nonnegative dose, A | W ~ Exp(rate 1 + 0.5 W), Shift(0.5) uncapped.  True ratio
exp(rate * 0.5) on a >= 0.5 and 0 below.  Ratio RMSE per rule, no declared support unless said."""
import sys, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import cleverly.interventions.policy as pm
from tests.unit import test_classifier_policy_steps as t
from cleverly.data import CausalData
from cleverly.interventions import Shift, Support
from cleverly.interventions.policy import PolicySet
from cleverly.learners.crossfit import make_folds
REAL = pm._policy_steps
def parent(b, frame, n, bounds, observed):
    if bounds is not None: return REAL(b, frame, n, bounds, observed)
    nat = np.asarray(observed, float)
    def steps(dose, rows, fold, train):
        s = nat[train]; return REAL(b, frame, n, (np.full(n, s.min()), np.full(n, s.max())), observed)(dose, rows, fold, train)
    return steps
out = {k: [] for k in ("shipped", "parent", "declared", "omit")}
low = {k: [] for k in out}
for d in range(10):
    rng = np.random.default_rng(d); n = 2000
    w = rng.uniform(0, 1, n); rate = 1 + 0.5 * w
    a = rng.exponential(1 / rate)
    frame = pd.DataFrame({"W": w, "A": a, "Y": rng.normal(a + w)})
    r0 = np.where(a >= 0.5, np.exp(rate * 0.5), 0.0)
    base = CausalData.from_frame(frame, outcome="Y", treatment="A", covariates=["W"], treatment_kind="continuous")
    for k in out:
        data = base.with_dose_declarations(Support(0.0, np.inf)) if k == "declared" else base
        if k == "parent": pm._policy_steps = parent
        try:
            rn = PolicySet.evaluate_by_classifier((Shift(0.5, cap=None),), data, t.OmitLogit() if k == "omit" else t.Logit(), make_folds(n, 5, random_state=0)).ratio[:, 0]
        finally:
            pm._policy_steps = REAL
        out[k].append(float(np.sqrt(np.mean((rn - r0) ** 2))))
        low[k].append(float(np.mean(rn[a < 0.5])))
for k in out: print(f"{k:9s} RMSE med {np.median(out[k]):.4f}  mean ratio on a<0.5 (truth 0) {np.median(low[k]):.3f}")
