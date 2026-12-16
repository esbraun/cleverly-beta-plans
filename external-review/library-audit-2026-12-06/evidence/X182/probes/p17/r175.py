import sys; sys.path.insert(0,'/tmp/claude-0/a3')
from common import *
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly import ATE, CausalStudy, PointTreatment, TMLEMethod, CaseControl
from tests.unit.test_replicate_weights import _brr_frame
from tests.unit import _two_phase_support as law

def run(design_kw, frame, weights="wt"):
    study = CausalStudy(frame, design=PointTreatment(outcome="y", treatment="a", adjustment=("w1",), weights=weights, **design_kw))
    return lambda: study.estimate(ATE(), TMLEMethod(), outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression())

frame, design = _brr_frame(L=16, per=4)
frame["c"] = (np.arange(len(frame)) % 2).astype(int)
check("175 replicates + phase_two", run(dict(replicates=design, phase_two="c", phase_one=("w1","a")), frame), "CapabilityError","implementation_gap","replicate")
# case control
frame2, design2 = _brr_frame(L=16, per=4)
frame2["y"] = frame2["y"].astype(int)
from cleverly.data.replicates import ReplicateDesign
design2 = ReplicateDesign(columns=design2.columns, type="BRR", combined=False)
q0 = float(frame2["y"].mean())
check("175 replicates + case_control", run(dict(replicates=design2, case_control=CaseControl(prevalence=0.3)), frame2, weights=None), "CapabilityError","implementation_gap","replicate")
try:
    run(dict(replicates=design2, case_control=CaseControl(prevalence=0.3)), frame2, weights=None)()
except Exception as e: print("   ", e.refusal.roadmap, "|", str(e)[:500])
