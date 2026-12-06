"""Shared fixtures for X172 probes (pinned cleverly-tmle main 7fec4e78)."""
import numpy as np, pandas as pd
from sklearn.base import BaseEstimator, RegressorMixin, ClassifierMixin, clone
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import ATE, CausalStudy, PointTreatment

def frame(n=500, seed=0, p=4, effect=1.0, binary_y=False):
    rng = np.random.default_rng(seed)
    W = rng.normal(size=(n, p))
    g = 1 / (1 + np.exp(-(0.4 * W[:, 0] - 0.3 * W[:, 1])))
    A = rng.binomial(1, g)
    mu = effect * A + W[:, 0] + 0.5 * W[:, 1] - 0.25 * W[:, 2]
    Y = rng.binomial(1, 1 / (1 + np.exp(-0.5 * mu))) if binary_y else mu + rng.normal(size=n)
    df = pd.DataFrame(W, columns=[f"W{j+1}" for j in range(p)])
    df["A"] = A; df["Y"] = Y.astype(float)
    return df

def design(p=4):
    return PointTreatment(outcome="Y", treatment="A", adjustment=tuple(f"W{j+1}" for j in range(p)))

class FirstK(BaseEstimator):
    """Fits the wrapped learner on the first k columns only (ignores appended noise columns)."""
    def __init__(self, base=None, k=5):
        self.base = base; self.k = k
    def fit(self, X, y, sample_weight=None):
        self.model_ = clone(self.base)
        X = np.asarray(X)[:, : self.k]
        self.model_.fit(X, y) if sample_weight is None else self.model_.fit(X, y, sample_weight=sample_weight)
        if hasattr(self.model_, "classes_"): self.classes_ = self.model_.classes_
        return self
    def predict(self, X): return self.model_.predict(np.asarray(X)[:, : self.k])
    def predict_proba(self, X): return self.model_.predict_proba(np.asarray(X)[:, : self.k])

class FirstKReg(FirstK, RegressorMixin): pass
class FirstKClf(FirstK, ClassifierMixin): pass

COUNT = {"fit": 0}
class CountedReg(LinearRegression):
    def fit(self, X, y, sample_weight=None):
        COUNT["fit"] += 1; return super().fit(X, y, sample_weight=sample_weight)
class CountedClf(LogisticRegression):
    def fit(self, X, y, sample_weight=None):
        COUNT["fit"] += 1; return super().fit(X, y, sample_weight=sample_weight)
