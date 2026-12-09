"""Exploration: the design each learner sees on the missing-outcome, CDE and known routes."""
import warnings, numpy as np
from sklearn.base import BaseEstimator, ClassifierMixin
from cleverly import CausalStudy, PointTreatment, ATE, NaturalCourseMean, ControlledDirectEffect, PopulationAttributableRisk
from _law import *
warnings.simplefilter("ignore")
class Spy(BaseEstimator, ClassifierMixin):
    def __init__(self, tag=""): self.tag = tag
    def fit(self, X, y, sample_weight=None):
        X0 = X; X = np.asarray(X, float)
        cols = list(getattr(X0, "columns", []))
        print(f"  fit {self.tag}: X{X.shape} cols={cols[:9]} y-levels={np.unique(y)[:4]} first-row={np.round(X[0,:8],3)}")
        self.classes_ = np.unique(y); return self
    def predict_proba(self, X):
        n = np.asarray(X).shape[0]; return np.column_stack([np.full(n, .5), np.full(n, .5)])
    def predict(self, X): return np.zeros(np.asarray(X).shape[0])
for label, df, dkw, est in [
    ("missing ey_obs", draw(300, 1, missing=True), dict(missingness="D"), NaturalCourseMean()),
    ("missing PAR", draw(300, 1, missing=True), dict(missingness="D"), PopulationAttributableRisk(reference=0)),
    ("CDE", draw(300, 1, intermediate=True), dict(intermediate="Z"), ControlledDirectEffect(intermediate=1.0)),
]:
    print(label)
    print(" row0", df.iloc[0].round(3).to_dict())
    st = CausalStudy(df, design=PointTreatment(outcome="Y", treatment="A", adjustment=COV, **dkw))
    st.identify(est).estimate(outcome_learner=Spy("Q"), treatment_learner=Spy("g"), missingness_learner=Spy("pi"), intermediate_learner=Spy("qz"), cross_fit=False, random_state=1)
