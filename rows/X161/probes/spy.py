import numpy as np
from sklearn.base import BaseEstimator, ClassifierMixin, RegressorMixin, clone
from sklearn.linear_model import LogisticRegression, LinearRegression
CALLS = {"fit": 0}
class SpyClf(ClassifierMixin, BaseEstimator):
    def __init__(self, C=1.0): self.C = C
    def fit(self, X, y, sample_weight=None):
        CALLS["fit"] += 1; self.m_ = LogisticRegression(C=self.C, max_iter=1000).fit(X, y, sample_weight=sample_weight); self.classes_ = self.m_.classes_; return self
    def predict_proba(self, X): return self.m_.predict_proba(X)
    def predict(self, X): return self.m_.predict(X)
class SpyReg(RegressorMixin, BaseEstimator):
    def fit(self, X, y, sample_weight=None):
        CALLS["fit"] += 1; self.m_ = LinearRegression().fit(X, y, sample_weight=sample_weight); return self
    def predict(self, X): return self.m_.predict(X)
