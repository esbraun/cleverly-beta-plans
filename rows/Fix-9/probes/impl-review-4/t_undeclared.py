"""Law T (truncated to [-2, 4.5]) with Shift(1, cap=4.5): ratio RMSE when the support is not
declared, under the shipped rule (+-inf), the parent rule (fold observed range), the declared
support, and no steps.  Also the mean error on the bottom stretch a < LOW + 1."""
import sys, warnings
sys.path.insert(0, "/home/user/cleverly-beta-plans/rows/Fix-9/probes/pilot-read")
warnings.simplefilter("ignore")
import numpy as np
from tests.unit import test_classifier_policy_steps as t
from tests import mtp_density_tails_law as law
from cleverly.data import CausalData
from cleverly.interventions import Shift, Support
from cleverly.interventions.policy import PolicySet
from cleverly.learners.crossfit import make_folds
from steps_rules import rule

pol = Shift(1.0, cap=law.HIGH)
res = {k: [] for k in ("shipped", "parent", "declared", "omit")}
bottom = {k: [] for k in res}
for draw in range(int(sys.argv[1]) if len(sys.argv) > 1 else 10):
    n = 2000
    frame = law.draw("T", n, 9400 * n + draw + 100000)
    w1, w2, a, _ = law.columns(frame)
    r0 = law.r0("T", a, w1, w2)
    base = CausalData.from_frame(frame, outcome="Y", treatment="A", covariates=["W1", "W2"], treatment_kind="continuous")
    for name in res:
        data = base.with_dose_declarations(Support(law.LOW, law.HIGH)) if name == "declared" else base
        learner = t.OmitLogit() if name == "omit" else t.Logit()
        with rule("current" if name == "parent" else "support"):
            rn = PolicySet.evaluate_by_classifier((pol,), data, learner, make_folds(n, 5, random_state=0)).ratio[:, 0]
        res[name].append(float(np.sqrt(np.mean((rn - r0) ** 2))))
        low = a < law.LOW + 1.0
        bottom[name].append(float(np.mean((rn - r0)[low])))
for name in res:
    print(f"{name:9s} RMSE median {np.median(res[name]):.4f} mean {np.mean(res[name]):.4f}  bottom bias median {np.median(bottom[name]):+.4f}")
