"""Saturated cell-mean learners for the X168 exact-identity probes."""
import numpy as np
from sklearn.base import BaseEstimator, ClassifierMixin, RegressorMixin


def _keys(X):
    X = np.asarray(X, dtype=float)
    return [tuple(np.round(r, 9)) for r in X]
class CellMean(RegressorMixin, BaseEstimator):
    def fit(self, X, y, sample_weight=None):
        y = np.asarray(y, float); w = np.ones_like(y) if sample_weight is None else np.asarray(sample_weight, float)
        s, c = {}, {}
        for k, yi, wi in zip(_keys(X), y, w):
            s[k] = s.get(k, 0) + wi * yi; c[k] = c.get(k, 0) + wi
        self.m_ = {k: s[k] / c[k] for k in s}; self.g_ = float(np.sum(w * y) / np.sum(w)); return self
    def predict(self, X):
        return np.array([self.m_.get(k, self.g_) for k in _keys(X)])
class CellClf(ClassifierMixin, BaseEstimator):
    def fit(self, X, y, sample_weight=None):
        y = np.asarray(y); self.classes_ = np.unique(y)
        self.r_ = CellMean().fit(X, (y == self.classes_[-1]).astype(float), sample_weight); return self
    def predict_proba(self, X):
        p = np.clip(self.r_.predict(X), 0, 1)
        return np.column_stack([1 - p, p]) if len(self.classes_) == 2 else p[:, None]
    def predict(self, X):
        return self.classes_[(self.predict_proba(X)[:, -1] > 0.5).astype(int)]

