"""The learners of the repeat's example B4."""
import numpy as np
from sklearn.base import BaseEstimator, ClassifierMixin, RegressorMixin

class Pooled(RegressorMixin, BaseEstimator):
    """Means of S == 2 and of the rest, among the followers."""
    @staticmethod
    def key(X): return (X[:, 0] == 2) * 1
    def fit(self, X, y, sample_weight=None):
        X = np.asarray(X, float); k = self.key(X); self.m_ = {c: np.mean(np.asarray(y)[k == c]) for c in np.unique(k)}; return self
    def predict(self, X): return np.array([self.m_.get(c, .5) for c in self.key(np.asarray(X, float))])
class Prob(ClassifierMixin, BaseEstimator):
    def __init__(self, last=None): self.last = last
    def fit(self, X, y, sample_weight=None):
        X, y = np.asarray(X, float)[:, 0], np.asarray(y); self.classes_ = np.unique(y); self.m_ = {c: np.mean(y[X == c]) for c in np.unique(X)}
        if self.last: self.m_[2.0] = self.last
        return self
    def predict_proba(self, X): p = np.array([self.m_[c] for c in np.asarray(X, float)[:, 0]]); return np.column_stack([1 - p, p])
