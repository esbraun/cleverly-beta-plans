import sys; sys.path.insert(0,'/tmp/claude-0/a3')
from common import *
import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import CausalStudy, PointTreatment, RegimeContrast, RegimeMean, IncrementalMean, IncrementalEffect, ModifiedTreatmentPolicy
from cleverly.estimators import TMLE
from cleverly.interventions import Incremental, Shift, Static
from cleverly.msm import MSM
from tests.unit.test_intervention_kind_refusals import binary, dose
from tests.unit._natural_course_support import never_fit_learners
from tests import discrete_law as law

def show(label, fn, cls=None, code=None, rm=None):
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore"); fn()
        print(f"[MISMATCH] {label}: NO EXCEPTION"); return
    except Exception as e:
        rf = getattr(e,'refusal',None)
        ok = (cls is None or type(e).__name__==cls) and (code is None or (rf and str(rf.reason)==code)) and (rm is None or (rf and rf.roadmap==rm))
        print(f"[{'TIED' if ok else 'MISMATCH'}] {label}: {type(e).__name__} {rf and rf.reason} roadmap={rf and rf.roadmap} | {str(e)[:170]!r}")

import warnings
L = never_fit_learners()
M = MSM(design=lambda a, w: np.column_stack([np.ones(len(w)), np.full(len(w), float(a))]), terms=("(intercept)","a"), design_kind="known")
# two axis keywords
show("1151 interventions= + policies=", lambda: TMLE(interventions=[Static(1, name="a")], policies=[Shift(0.5, cap=None, name="s")], **L), "CapabilityError","implementation_gap","X57")
show("1151 interventions= + incremental=", lambda: TMLE(interventions=[Static(1, name="a")], incremental=[Incremental(2.0, name="i")], **L), "CapabilityError","implementation_gap","X57")
show("1151 msm= + interventions=", lambda: TMLE(msm=M, interventions=[Static(1, name="a")], **L), "CapabilityError","implementation_gap","X57")
show("1151 msm= + policies=", lambda: TMLE(msm=M, policies=[Shift(0.5, cap=None, name="s")], **L), "CapabilityError","implementation_gap","X57")
show("1151 ey1 + ey_regime estimands", lambda: TMLE(interventions=[Static(1, name="a")], estimands=("ey1","ey_regime"), **L).fit(law.frame(), outcome="Y", treatment="A", covariates=("W",)), None, None)
# typed estimand
show("1151 Incremental in RegimeContrast (identify)", lambda: binary().identify(RegimeContrast(regimens=(Static(1), Incremental(2.0)))), "CapabilityError","implementation_gap","X57")
show("1151 Shift in RegimeMean (identify)", lambda: binary().identify(RegimeMean(regimens=(Static(1), Shift(0.5, cap=None)))), "CapabilityError","implementation_gap","X57")
show("1151 only-other-kind: Static alone in IncrementalMean", lambda: binary().identify(IncrementalMean((Static(1),))), "CapabilityError","api_redirection")
show("1151 only-other-kind: Incremental alone in ModifiedTreatmentPolicy", lambda: dose().identify(ModifiedTreatmentPolicy(policies=(Incremental(2.0),))), "CapabilityError","api_redirection")
show("1151 only-other-kind: Incremental alone in RegimeMean", lambda: binary().identify(RegimeMean(regimens=(Incremental(2.0),))), "CapabilityError","api_redirection")

show("1151 estimands ey1+ey_regime WITHOUT interventions", lambda: TMLE(estimands=("ey1","ey_regime"), **L).fit(law.frame(), outcome="Y", treatment="A", covariates=("W",)))
