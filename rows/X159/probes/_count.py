"""Counting learners for X159 probes (fit calls in this process)."""
from sklearn.linear_model import LinearRegression, LogisticRegression
CALLS = {"n": 0}
class CountingLogit(LogisticRegression):
    def fit(self, X, y, sample_weight=None):
        CALLS["n"] += 1
        return super().fit(X, y, sample_weight=sample_weight)
class CountingOLS(LinearRegression):
    def fit(self, X, y, sample_weight=None):
        CALLS["n"] += 1
        return super().fit(X, y, sample_weight=sample_weight)
