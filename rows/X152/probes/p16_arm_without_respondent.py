"""X152-F4: an arm the target reads holds rows but no observed outcome.

Run with ``--pre`` to patch the refusal away and show the pre-fix behaviour
(estimates that read supported); without it every fit should refuse.
"""
import sys
import warnings

sys.path.insert(0, ".")
import numpy as np
from sklearn.linear_model import LogisticRegression

from cleverly import ATE, CausalStudy, NaturalCourseMean, PointTreatment, PopulationAttributableRisk
from cleverly.estimators import TMLE
from _law import COV, draw

if "--pre" in sys.argv:
    TMLE._refuse_arm_without_respondent = lambda self, d, e: None
warnings.simplefilter("ignore")
LR = LogisticRegression(max_iter=500)
frame = draw(1500, 52, missing=True)
frame.loc[frame.A == 0, "D"] = 0
frame.loc[frame.A == 0, "Y"] = np.nan
design = PointTreatment(outcome="Y", treatment="A", adjustment=COV, missingness="D")
failures = 0
for est in (NaturalCourseMean(), PopulationAttributableRisk(reference=0), ATE()):
    for cf in (False, True):
        try:
            r = CausalStudy(frame, design=design).identify(est).estimate(
                outcome_learner=LR, treatment_learner=LR, missingness_learner=LR,
                random_state=2, cross_fit=cf,
            )
            row = r.to_frame()[["psi", "ci_lower", "ci_upper", "support"]].round(4).to_dict("records")
            print(type(est).__name__, "cross_fit" if cf else "in_sample", row)
            failures += "--pre" not in sys.argv
        except Exception as e:  # noqa: BLE001
            msg = str(e)
            ok = "none with an observed outcome" in msg and "cross_fit=False" not in msg
            print(type(est).__name__, "cross_fit" if cf else "in_sample", "REFUSED" if ok else "WRONG REFUSAL", msg[:100])
            failures += not ok and "--pre" not in sys.argv
print("failures:", failures)
sys.exit(bool(failures))
