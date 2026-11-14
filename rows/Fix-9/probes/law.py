"""Fix-9 scratch: a point-treatment Gaussian-dose law with a closed-form EIF for Shift(+delta).

W1 ~ N(0,1), W2 ~ Bern(1/2), A | W ~ N(c(W), SIGMA^2), c(W) = 1 + 0.5 W1 + 0.5 W2.
Y = Q(A, W) + N(0, 1), Q(a, w) = 0.5 a - 0.1 a^2 + w1 + 0.5 w2 + 0.3 a w1.
psi = E Q(A + delta, W); EIF = r0(A,W)(Y - Q(A,W)) + Q(A + delta, W) - psi,
r0(a, w) = phi((a - delta - c)/s) / phi((a - c)/s).
A truncated variant draws A from N(c, s^2) truncated to [LO, HI] with Shift(delta, cap=HI).
"""
from __future__ import annotations

import numpy as np
from scipy.stats import norm
from sklearn.base import BaseEstimator

SIGMA = 1.5
DELTA = 1.0
LO, HI = -2.0, 4.5


def c_of(w1, w2):
    return 1.0 + 0.5 * np.asarray(w1, float) + 0.5 * np.asarray(w2, float)


def q0(a, w1, w2):
    a = np.asarray(a, float)
    return 0.5 * a - 0.1 * a**2 + w1 + 0.5 * w2 + 0.3 * a * w1


def draw(n, seed, truncated=False):
    rng = np.random.default_rng(seed)
    w1 = rng.standard_normal(n)
    w2 = rng.integers(0, 2, n).astype(float)
    c = c_of(w1, w2)
    if truncated:
        lo = norm.cdf((LO - c) / SIGMA)
        hi = norm.cdf((HI - c) / SIGMA)
        u = lo + (hi - lo) * rng.random(n)
        a = c + SIGMA * norm.ppf(u)
    else:
        a = c + SIGMA * rng.standard_normal(n)
    y = q0(a, w1, w2) + rng.standard_normal(n)
    import pandas as pd

    return pd.DataFrame({"W1": w1, "W2": w2, "A": a, "Y": y})


def r0(a, w1, w2, truncated=False, delta=DELTA):
    c = c_of(w1, w2)
    a = np.asarray(a, float)
    num = norm.pdf((a - delta - c) / SIGMA)
    den = norm.pdf((a - c) / SIGMA)
    if not truncated:
        return num / den
    # truncated to [LO, HI], Shift(delta, cap=HI): moved piece s + delta <= HI, held s > HI - delta
    moved = (a - delta >= LO) & (a <= HI)
    out = np.where(moved, num / den, 0.0)
    out = out + (a > HI - delta)
    return out


def shifted(a, truncated=False, delta=DELTA):
    a = np.asarray(a, float)
    if not truncated:
        return a + delta
    return np.where(a + delta <= HI, a + delta, a)


def eif(frame, psi, truncated=False):
    w1, w2, a, y = (frame[k].to_numpy(float) for k in ("W1", "W2", "A", "Y"))
    return r0(a, w1, w2, truncated) * (y - q0(a, w1, w2)) + q0(shifted(a, truncated), w1, w2) - psi


def truth(truncated=False, n=4_000_000, seed=99):
    f = draw(n, seed, truncated)
    w1, w2, a = (f[k].to_numpy(float) for k in ("W1", "W2", "A"))
    vals = q0(shifted(a, truncated), w1, w2)
    psi = float(vals.mean())
    curve = eif(f, psi, truncated)
    return psi, float(curve.std())


class LinearOutcome(BaseEstimator):
    """Correct outcome regression: OLS on [A, A^2, W1, W2, A W1] (design columns W1, W2, A?)."""

    def __init__(self, a_col=0):
        self.a_col = a_col

    def _x(self, X):
        X = np.asarray(X, float)
        a = X[:, self.a_col]
        rest = np.delete(X, self.a_col, axis=1)
        return np.column_stack([np.ones(len(X)), a, a**2, rest, a * rest[:, 0]])

    def fit(self, X, y, sample_weight=None):
        Z = self._x(X)
        self.coef_ = np.linalg.lstsq(Z, np.asarray(y, float), rcond=None)[0]
        return self

    def predict(self, X):
        return self._x(X) @ self.coef_


class OracleHazard(BaseEstimator):
    """Exact pooled-hazard probabilities of N(c(W), SIGMA^2) on bins; design [W1, W2, bin]."""

    bin_design = "index"

    def __init__(self, edges=(), truncated=False):
        self.edges = edges
        self.truncated = truncated

    def fit(self, X, y, sample_weight=None):
        self.classes_ = np.array([0.0, 1.0])
        return self

    def predict_proba(self, X):
        d = np.asarray(X, float)
        e = np.asarray(self.edges, float)
        idx = np.rint(d[:, 2]).astype(int)
        c = c_of(d[:, 0], d[:, 1])
        lo_s, hi_s = (LO, HI) if self.truncated else (-np.inf, np.inf)
        last = len(e) - 2
        lower = np.where(idx == 0, lo_s, e[idx])
        upper = np.where(idx == last, hi_s, e[np.minimum(idx + 1, last + 1)])
        F = lambda x: norm.cdf((x - c) / SIGMA)
        mass = F(hi_s) - F(lo_s)
        below = (F(lower) - F(lo_s)) / mass
        reached = (F(upper) - F(lo_s)) / mass
        surv = 1.0 - below
        h = np.divide(reached - below, surv, out=np.ones_like(below), where=surv > 1e-15)
        h = np.clip(h, 1e-12, 1 - 1e-12)
        return np.column_stack([1 - h, h])


class InteractedHazard(BaseEstimator):
    """Pooled-hazard logistic with a free W slope per bin: [W, idx, ind, ind x W] (design W1, W2, idx, ind...)."""

    def __init__(self, C=1.0):
        self.C = C

    def _x(self, X):
        X = np.asarray(X, float)
        w = X[:, :2]
        ind = X[:, 3:]
        return np.column_stack([X, ind * w[:, :1], ind * w[:, 1:2]])

    def fit(self, X, y, sample_weight=None):
        from sklearn.linear_model import LogisticRegression
        self.m_ = LogisticRegression(C=self.C, max_iter=3000).fit(self._x(X), y, sample_weight=sample_weight)
        self.classes_ = self.m_.classes_
        return self

    def predict_proba(self, X):
        return self.m_.predict_proba(self._x(X))
