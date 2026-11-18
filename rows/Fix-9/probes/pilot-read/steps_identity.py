"""Which classifier cases the support-only rule changes, with a cheap logistic classifier:
the ratio under the support rule, the current (observed-range) rule and no steps."""
import sys, warnings
sys.path.insert(0, "/home/user/cleverly-tmle"); sys.path.insert(0, "/home/user/cleverly-beta-plans/rows/Fix-9/probes/pilot-read")
warnings.simplefilter("ignore")
import numpy as np
from sklearn.linear_model import LogisticRegression
from cleverly.data import CausalData
from cleverly.interventions.policy import PolicySet
from cleverly.learners.crossfit import make_folds
from tests import mtp_density_tails_law as law
from tests.studies import mtp_density_tails_fits as fits
from steps_rules import rule
class Logit(LogisticRegression):
    def __init__(self, C=1e6, max_iter=5000): super().__init__(C=C, max_iter=max_iter)
class Omit(Logit):
    policy_steps = "omit"
for case in ("G", "T", "C", "S", "Gcap", "Bp2", "Gscale"):
    if case not in fits.CASES: continue
    frame = law.draw(fits.law_of(case), 1000, 12345)
    data = CausalData.from_frame(frame, outcome="Y", treatment="A", covariates=["W1", "W2"], treatment_kind="continuous")
    declared = fits.support(case, route="classifier")
    if declared is not None: data = data.with_dose_declarations(declared)
    out = {}
    for name, learner, rname in (("support", Logit(), "support"), ("current", Logit(), "current"), ("omit", Omit(), "support")):
        with rule(rname):
            out[name] = PolicySet.evaluate_by_classifier((fits.policy(case),), data, learner, make_folds(1000, 5, random_state=0)).ratio[:, 0]
    print(f"{case:5s} declared={declared is not None!s:5s} support==current {np.array_equal(out['support'], out['current'])} "
          f"support==no-steps {np.array_equal(out['support'], out['omit'])} max|support-current| {np.max(np.abs(out['support']-out['current'])):.3g}", flush=True)
print("cases:", {c: fits.CASES[c] for c in fits.CASES})
print("declared on laws:", {c: fits.support(c, route=r) is not None for c in fits.CASES for r in ("classifier",)})
