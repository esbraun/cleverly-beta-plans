import sys; sys.path.insert(0,'/tmp/claude-0/a3')
from common import *
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly.longitudinal import SurvivalCTMLE
from cleverly.interventions import Incremental, Stochastic, ModifiedPolicy, RiskRatioTilt
from tests.unit import test_survival_ctmle as t
from tests.unit.test_survival_ctmle import _Refuse, _data, _survival_frame, ARMS
import cleverly.longitudinal as L
print([n for n in dir(L) if 'Regimen' in n or 'Policy' in n])
frame = _survival_frame()
data = _data(frame)
def fit(regs, d=data):
    return lambda: SurvivalCTMLE(regs, outcome_learner=_Refuse()).fit(d)
for name, regs in (("incremental", {"tilt": Incremental(2.0), "a0": 0}),
                   ("riskratiotilt", {"tilt": RiskRatioTilt(1.5), "a0": 0}) if True else None,
                   ("modified", {"mtp": ModifiedPolicy("flip", apply=lambda a, h: 1 - a, policy_kind="known"), "a0":0})):
    try:
        check("880 "+name, fit(regs), "CapabilityError","implementation_gap","modified treatment policy|odds tilt")
    except Exception as e: print("880", name, "setup err", type(e), str(e)[:200])
from cleverly.datasets import make_longitudinal
fr,_ = make_longitudinal(n=200, seed=0)
check("880 sequential (treatment at several nodes + time-varying)", lambda: SurvivalCTMLE({"always":1,"never":0}, outcome_learner=_Refuse()).fit(fr, outcome="Y", treatment=["A1","A2"], baseline=["W1","W2"], time_varying=[[],["L2"]], censoring=["C1","C2"]), "CapabilityError","implementation_gap","several nodes|measured after baseline")
# 881
f2 = frame.assign(p=0.5, q=0.5)
try:
    d = _data(f2, treatment_probabilities={0:"q",1:"p"})
    check("881 known treatment probabilities", lambda: SurvivalCTMLE(ARMS, outcome_learner=_Refuse()).fit(d), "CapabilityError","api_redirection","declares them known")
except Exception as e: print("881 container refuses first:", type(e).__name__, str(e)[:300])
import inspect
from cleverly.longitudinal import LongitudinalData
print([p for p in inspect.signature(LongitudinalData.from_time_to_event).parameters])
f3 = frame.assign(c1=0.9, c2=0.9)
try:
    d2 = _data(f3, censoring_probabilities={1.0:"c1"})
    check("881 known censoring probabilities", lambda: SurvivalCTMLE(ARMS, outcome_learner=_Refuse()).fit(d2), "CapabilityError","api_redirection","declares them known")
except Exception as e: print("881 censoring: container refuses first:", type(e).__name__, str(e)[:300])
