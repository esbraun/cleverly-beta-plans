"""X168 probe 07: planned_fits against counted learner fits on TimeToEvent routes."""
import warnings
import numpy as np
from sklearn.base import BaseEstimator, ClassifierMixin, RegressorMixin, clone
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import CausalStudy, RegimeMean, RegimeContrast, TimeToEvent
from cleverly.datasets import make_point_survival
warnings.simplefilter("ignore")
COUNT = {"n": 0}
class CReg(LinearRegression):
    def fit(self, X, y, sample_weight=None):
        COUNT["n"] += 1; return super().fit(X, y, sample_weight=sample_weight)
class CClf(LogisticRegression):
    def fit(self, X, y, sample_weight=None):
        COUNT["n"] += 1; return super().fit(X, y, sample_weight=sample_weight)
frame, _ = make_point_survival(n=2000, seed=3, n_times=4, causes=2)
design = TimeToEvent(time="time", event="event", treatment="A", baseline=("W1", "W2"), grid=(1, 2, 3, 4), causes={1: "relapse", 2: "death"})
for label, est, kw in [
    ("im mean xf", RegimeMean({"arm1": 1, "arm0": 0}, horizons=(1, 2, 3, 4)), dict(outcome_learner=CReg(), pseudo_learner=CReg())),
    ("im contrast h4 xf", RegimeContrast({"arm1": 1, "arm0": 0}, reference="arm0", horizons=(4,)), dict(outcome_learner=CReg(), pseudo_learner=CReg())),
    ("im mean insample", RegimeMean({"arm1": 1, "arm0": 0}, horizons=(1, 2, 3, 4)), dict(outcome_learner=CReg(), pseudo_learner=CReg(), cross_fit=False)),
    ("hazard one_step xf", RegimeMean({"arm1": 1, "arm0": 0}, horizons=(1, 2, 3, 4)), dict(outcome_learner=CClf(max_iter=1000), survival_model="hazard", targeting="one_step")),
    ("hazard iterative xf", RegimeMean({"arm1": 1, "arm0": 0}, horizons=(1, 2, 3, 4)), dict(outcome_learner=CClf(max_iter=1000), survival_model="hazard")),
]:
    kw.update(treatment_learner=CClf(max_iter=1000), censoring_learner=CClf(max_iter=1000))
    planned = CausalStudy(frame, design=design).planned_fits(est, **kw)
    COUNT["n"] = 0
    CausalStudy(frame, design=design).estimate(est, **kw)
    print(f"{label}: planned {planned}  counted {COUNT['n']}")
