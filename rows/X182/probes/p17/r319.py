import sys; sys.path.insert(0,'/tmp/claude-0/a3')
from common import *
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly.data import CausalData
from cleverly.dose_response import DoseResponse
from cleverly.estimators import DoseResponseTMLE
from tests.unit.test_dose_response import _sample, FIT_CURVE
fr = _sample(600, 3)
def est(): return DoseResponseTMLE(FIT_CURVE, outcome_learner=LogisticRegression(max_iter=1000), treatment_learner=LogisticRegression(max_iter=1000), random_state=0, n_folds=3)
d = CausalData.from_frame(fr, outcome="Y", treatment="A", covariates=["W"], treatment_kind="continuous")
atoms = d.with_dose_declarations(dose_atoms=(2.0,))
check("319 dose atoms", lambda: est().fit(atoms), "CapabilityError","implementation_gap","dose atoms")
try: est().fit(atoms)
except Exception as e: print("   roadmap:", e.refusal.roadmap)
# known mechanism on continuous: try each form
fr2 = fr.copy(); fr2["p"] = 0.5
for label, kw in (("array", dict(treatment_probabilities=np.full(len(fr2),0.5))), ("mapping", dict(treatment_probabilities={0.0:"p"}))):
    try:
        dk = CausalData.from_frame(fr2, outcome="Y", treatment="A", covariates=["W"], treatment_kind="continuous", **kw)
        check("319 known mechanism ("+label+")", lambda: est().fit(dk), "CapabilityError","implementation_gap","declared treatment mechanism")
    except Exception as e:
        print("  319 known mechanism", label, "failed to build:", type(e).__name__, str(e)[:250])

from tests.unit.test_dose_response_study import _frame, _curve, _study
from cleverly import DoseResponseCurve
for label, design, mod in (("dose_atoms", {"dose_atoms":(0.0,)}, lambda f: f.loc[:39,"A"].__setitem__(slice(None),0.0) ), ("known mechanism", {"treatment_probabilities":{1.0:"g"}}, lambda f: f.__setitem__("g",0.3))):
    f = _frame()
    if label=="dose_atoms": f.loc[:39,"A"]=0.0
    else: f["g"]=0.3
    def go(f=f, design=design): _study(f, **design).identify(DoseResponseCurve(_curve()))
    check("319 study route "+label, go, "CapabilityError","implementation_gap")
    try: go()
    except Exception as e: print("   roadmap:", e.refusal.roadmap, "|", str(e)[:200])
