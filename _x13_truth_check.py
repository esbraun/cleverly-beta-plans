import sys
import numpy as np
sys.path.insert(0, r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13")
from cleverly.datasets import make_point_survival
from cleverly.longitudinal import LTMLE, LongitudinalData
from tests.discrete_law_longitudinal import CellMeans
from tests.discrete_law_longitudinal_multivalue import CellProbabilities

cell = dict(outcome_learner=CellMeans(), treatment_learner=CellMeans(), censoring_learner=CellMeans())
for kw in [dict(n_times=3), dict(n_times=3, causes=2), dict(n_times=3, layout="wide", time_varying=True), dict(continuous_event_time=True, n_times=4)]:
    frame, truth = make_point_survival(n=40000, seed=7, **kw)
    if kw.get("layout") == "wide":
        data = LongitudinalData.from_frame(frame, outcome=["Y1","Y2","Y3"], treatment="A", baseline=["W1","W2"], time_varying=[[],["L2"],["L3"]], censoring=["C1","C2","C3"])
    else:
        data = LongitudinalData.from_time_to_event(frame, time="time", event="event", treatment="A", baseline=["W1","W2"], grid=[0.5,1,2,3] if kw.get("continuous_event_time") else None, causes={1:"relapse",2:"death"} if kw.get("causes")==2 else None)
    res = LTMLE({"arm0": 0, "arm1": 1}, n_folds=1, **cell).fit(data)
    worst = 0
    for name, value in truth.items():
        if name in res.estimates:
            z = (res[name].psi - value) / res[name].std_error
            worst = max(worst, abs(z))
        else:
            print("missing", name)
    print(kw, "max |z|", round(worst, 2), "n names", len(truth))
