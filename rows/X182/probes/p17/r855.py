import sys; sys.path.insert(0,'/tmp/claude-0/a3')
from common import *
import numpy as np
import cleverly
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import CausalStudy, RegimeMean, LongitudinalTreatment
from cleverly.datasets import make_longitudinal
from cleverly.longitudinal import LTMLE
frame,_ = make_longitudinal(n=100, seed=0)
design = LongitudinalTreatment(outcome="Y", treatment=["A1","A2"], baseline=["W1","W2"], time_varying=[[],["L2"]], censoring=["C1","C2"])
check("855 identify end-of-study", lambda: CausalStudy(frame, design=design).identify(RegimeMean({"always":1,"never":0}, restricted_horizons=(2,))), "CapabilityError","different_estimand","end-of-study mean")
frame2 = frame.copy(); frame2["Y1"] = np.where(frame2["C1"]==1, frame2["A1"], np.nan)
design2 = LongitudinalTreatment(outcome=cleverly.Repeated(["Y1","Y"]), treatment=["A1","A2"], baseline=["W1","W2"], time_varying=[[],["L2"]], censoring=["C1","C2"])
check("855 identify repeated", lambda: CausalStudy(frame2, design=design2).identify(RegimeMean({"always":1,"never":0}, restricted_horizons=(2,))), "CapabilityError","different_estimand","repeated outcome")
# engine fit
import inspect
print([p for p in inspect.signature(LTMLE.__init__).parameters][:40])
l = LTMLE(regimens={"always":1,"never":0}, restricted_horizons=(2,), outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(), n_folds=2, random_state=0)
check("855 engine fit end-of-study", lambda: l.fit(frame, outcome="Y", treatment=["A1","A2"], baseline=["W1","W2"], time_varying=[[],["L2"]], censoring=["C1","C2"]), "CapabilityError","different_estimand","end-of-study")
l2 = LTMLE(regimens={"always":1,"never":0}, restricted_horizons=(2,), outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(), n_folds=2, random_state=0)
check("855 engine fit repeated", lambda: l2.fit(frame2, outcome=cleverly.Repeated(["Y1","Y"]), treatment=["A1","A2"], baseline=["W1","W2"], time_varying=[[],["L2"]], censoring=["C1","C2"]), "CapabilityError","different_estimand","repeated")
