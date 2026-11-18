"""Rows on the side rule (a) uses (a - 1 below the sample minimum) under Shift(1), no declared
support, generic logistic, 5 folds: count, truth, fitted under rule (a) and with open sides, and
those rows' squared error under each rule.  Laws G, S (t5 tails) and C; 20 draws at 2,000."""
import sys, warnings
warnings.simplefilter("ignore")
import numpy as np
import cleverly.interventions.policy as pm
from cleverly.data import CausalData
from cleverly.interventions import Shift
from cleverly.interventions.policy import PolicySet
from cleverly.learners.crossfit import make_folds
from tests import mtp_density_tails_law as law
from tests.unit.test_classifier_policy_steps import Logit
REAL = pm._policy_steps
def opened(b, frame, n, bounds, observed, atoms=()):
    if bounds is None: bounds = (np.full(n, -np.inf), np.full(n, np.inf))
    return REAL(b, frame, n, bounds, observed, atoms)
for name in ("G", "S", "C"):
    rec = []
    for d in range(20):
        frame = law.draw(name, 2000, 557000 + d); w1, w2, a, _ = law.columns(frame)
        r0 = law.pdf(name, a - 1, w1, w2) / law.pdf(name, a, w1, w2)
        data = CausalData.from_frame(frame, outcome="Y", treatment="A", covariates=["W1", "W2"], treatment_kind="continuous")
        out = {}
        for k in ("a", "open"):
            pm._policy_steps = REAL if k == "a" else opened
            try:
                out[k] = PolicySet.evaluate_by_classifier((Shift(1.0, cap=None),), data, Logit(), make_folds(2000, 5, random_state=0)).ratio[:, 0]
            finally:
                pm._policy_steps = REAL
        low = a - 1 < a.min()
        ea, eo = (out["a"] - r0) ** 2, (out["open"] - r0) ** 2
        rec.append((low.sum(), r0[low].mean(), out["a"][low].mean(), out["open"][low].mean(), ea[low].sum() / ea.sum(), ea[low].sum(), eo[low].sum(), np.sqrt(ea.mean()), np.sqrt(eo.mean())))
    r = np.array(rec)
    print(f"{name}: rows {np.median(r[:,0]):.0f} | truth {np.mean(r[:,1]):.3f} | fitted (a) {np.mean(r[:,2]):.3f} open {np.mean(r[:,3]):.3f} | share of (a) sq err med {np.median(r[:,4]):.4f} max {np.max(r[:,4]):.4f} | their sq err sum (a) {np.mean(r[:,5]):.3f} open {np.mean(r[:,6]):.3f} | RMSE med (a) {np.median(r[:,7]):.4f} open {np.median(r[:,8]):.4f}", flush=True)
