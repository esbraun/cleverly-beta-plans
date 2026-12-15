import sys; sys.path.insert(0,'/tmp/claude-0/a3')
from common import *
import numpy as np, pandas as pd
from cleverly import CrossFitting, SplitPlan
from cleverly.estimators import TMLE
from tests.unit import test_arm_indexed_stacked_mar as am
from tests.unit._natural_course_support import NeverFit, never_fit_learners

print("=== 524 row 3: plan with no generator record")
check("524 SplitPlan w/o generator", lambda: CrossFitting(n_folds=4, split_plan=SplitPlan([list(np.arange(120)%4)])), "MethodConfigurationError","invalid_declaration","no generator record")
check("524 engine TMLE(split_plan=no generator)", lambda: TMLE(split_plan=SplitPlan([[0,1,0,1]]), n_folds=2, **never_fit_learners()), "MethodConfigurationError","invalid_declaration","no generator record")

print("=== 586: arm-indexed composition outside contract")
def eng(row_id, estimands=("ate",)):
    NeverFit.calls = 0
    am._engine_fit(am.BY_ID[row_id], estimands=estimands, stratify="none")
for rid in ("ctmle","continuous-without-q-bounds","fold-targeting"):
    r = check("586 "+rid, lambda rid=rid: eng(rid), "CapabilityError", None)
    print("     NeverFit.calls", NeverFit.calls)
try: eng("ctmle")
except Exception as e: print("   ctmle code", e.refusal.reason, e.refusal.roadmap)
try: eng("continuous-without-q-bounds")
except Exception as e: print("   cont code", e.refusal.reason, e.refusal.roadmap)
try: eng("fold-targeting")
except Exception as e: print("   foldtargeting code", e.refusal.reason, e.refusal.roadmap)

print("=== 588 minimum content")
for case in ("sample-nonrespondent","sample-arm-respondent","complement-respondent","complement-nonrespondent","complement-arm","complement-arm-respondent","complement-outcome"):
    NeverFit.calls = 0
    check("588 "+case, lambda case=case: am._preflight_fit(am._preflight_frame(case)), "DataError","invalid_declaration")
    print("     NeverFit.calls", NeverFit.calls)
