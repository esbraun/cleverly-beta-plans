import sys
import numpy as np
sys.path.insert(0, r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13")
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import CausalStudy, RegimeContrast, TimeToEvent, LongitudinalTreatment
from cleverly.datasets import make_point_survival
frame, truth = make_point_survival(n=1500, seed=2, continuous_event_time=True, n_times=4)
learners = dict(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000), censoring_learner=LogisticRegression(max_iter=1000), cross_fit=False)
study = CausalStudy(frame, design=TimeToEvent(time="time", event="event", treatment="A", baseline=["W1", "W2"], grid=[0.5, 1, 2, 3]))
eff = study.identify(RegimeContrast(regimens={"arm1": 1, "arm0": 0}, reference="arm0", horizons=[1, 3]))
print(eff.functional.treatment, eff.functional.history)
res = eff.estimate(**learners)
print(res.to_frame())
print(res.summary()[:1500])
f2, t2 = make_point_survival(n=1500, seed=3, layout="wide", n_times=3)
s2 = CausalStudy(f2, design=LongitudinalTreatment(outcome=["Y1","Y2","Y3"], treatment="A", baseline=["W1","W2"], censoring=["C1","C2","C3"]))
r2 = s2.estimate(RegimeContrast(regimens={"arm1": 1, "arm0": 0}, reference="arm0"), **learners)
print(r2.to_frame()[["name" if "name" in r2.to_frame() else r2.to_frame().columns[0], "psi"]])
