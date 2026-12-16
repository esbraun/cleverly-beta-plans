import sys; sys.path.insert(0,'/tmp/claude-0/a3')
from common import *
import numpy as np, pandas as pd, warnings
from sklearn.linear_model import LogisticRegression
from cleverly import CausalStudy, RegimeContrast, TimeToEvent
from cleverly.survival import ContinuousSurvivalTMLE
from tests.unit import test_continuous_survival as tc
from tests.unit import test_survival_ctmle as ts
from tests.unit.test_survival_ctmle import _Refuse, _survival_frame, _data
from cleverly.longitudinal import SurvivalCTMLE
import cleverly.longitudinal as L
print([n for n in dir(L) if 'DR' in n or 'Drift' in n])

def show(label, fn, cls="CapabilityError", code="implementation_gap", rm=None):
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore"); fn()
        print(f"[MISMATCH] {label}: NO EXCEPTION"); return
    except Exception as e:
        rf = getattr(e,'refusal',None)
        ok = type(e).__name__==cls and rf and str(rf.reason)==code and (rm is None or rf.roadmap==rm)
        print(f"[{'TIED' if ok else 'MISMATCH'}] {label}: {type(e).__name__} {rf and rf.reason} roadmap={rf and rf.roadmap} | {str(e)[:170]!r}")

# SurvivalCTMLE, three levels
frame = _survival_frame(); three = frame.copy(); three.loc[three.index[::5], "A"] = 2
show("1290 SurvivalCTMLE 3 levels", lambda: SurvivalCTMLE({"a1":1,"a0":0}, outcome_learner=_Refuse()).fit(_data(three)), rm="X62")
# SurvivalDRTMLE
try:
    from cleverly.longitudinal import SurvivalDRTMLE
    show("1290 SurvivalDRTMLE 3 levels", lambda: SurvivalDRTMLE({"a1":1,"a0":0}, outcome_learner=_Refuse()).fit(_data(three)), rm="X62")
except Exception as e: print("DRTMLE import/build", type(e), e)
# ContinuousSurvivalTMLE via study: three levels
s = tc._sample().copy()
s3 = s.copy(); s3.loc[s3.index[::5], "Z"] = 2
design = TimeToEvent(time="time", event="event", treatment="Z", baseline=["X3"], grid="continuous")
show("1290 ContinuousSurvivalTMLE study route 3 levels", lambda: CausalStudy(s3, design=design).identify(RegimeContrast({"a":0,"b":1,"c":2}, reference="a", horizons=[0.5])).estimate(random_state=0, cross_fit=False), rm="X6")
show("1290 ContinuousSurvivalTMLE engine 3 levels", lambda: tc._fit_columns(ContinuousSurvivalTMLE([1.0], cross_fit=False), s3), rm="X6")
# Adaptive TMLE
from tests.unit import test_atmle_refusals as ta
show("1290 adaptive TMLE 3 arms", lambda: CausalStudy(ta._frame(arms=3), design=ta._design()), rm="F40")
