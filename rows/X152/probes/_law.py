"""Shared laws, oracle and tripwire learners for X152 probes.

Binary treatment A, binary outcome Y, six normal covariates w0..w5; optional outcome
observation indicator D (missing at random given A, W), binary intermediate Z for the
CDE, and the declared design probability column ``p1`` (= P(A=1|W)).
"""
import numpy as np, pandas as pd
from sklearn.base import BaseEstimator, ClassifierMixin, RegressorMixin

def expit(x): return 1/(1+np.exp(-x))
def logit(p): return np.log(p/(1-p))
P = 6
COV = tuple(f"w{j}" for j in range(P))

def g_true(W): return np.clip(expit(0.6*W[:,0]-0.5*W[:,2]+0.3*W[:,4]), 0.08, 0.92)
def Q_bin(a, W, z=None):
    base = -0.4+0.7*a+0.8*W[:,0]-0.5*W[:,1]+0.4*a*W[:,3]
    if z is not None: base = base + 0.6*z - 0.5*a*z
    return expit(base)
def pi_true(a, W): return expit(1.2 + 0.5*a - 0.7*W[:,1] + 0.4*W[:,5])
def qz_true(a, W): return expit(-0.2 + 0.9*a + 0.5*W[:,2])

def draw(n, seed, missing=False, intermediate=False, arms=2):
    rng = np.random.default_rng(seed)
    W = rng.normal(size=(n, P))
    g = g_true(W); A = rng.binomial(1, g)
    df = pd.DataFrame(W, columns=list(COV))
    z = None
    if intermediate:
        z = rng.binomial(1, qz_true(A, W)); df["Z"] = z
    Y = rng.binomial(1, Q_bin(A, W, z)).astype(float)
    df["A"] = A; df["Y"] = Y; df["p1"] = g
    if missing:
        D = rng.binomial(1, pi_true(A, W)); df["D"] = D
        df.loc[D == 0, "Y"] = np.nan
    return df

class Tripwire(BaseEstimator, ClassifierMixin):
    """A classifier that raises if fitted: a declared mechanism must never fit it."""
    def __init__(self, label="treatment"): self.label = label
    def fit(self, X, y, sample_weight=None):
        raise RuntimeError(f"TRIPWIRE: {self.label} learner was fitted")
    def predict_proba(self, X): raise RuntimeError("TRIPWIRE predict")

class Constant(BaseEstimator, ClassifierMixin):
    """A deliberately wrong mechanism learner: predicts P(class 1) = c everywhere."""
    def __init__(self, c=0.3): self.c = c
    def fit(self, X, y, sample_weight=None):
        self.classes_ = np.unique(y); self.n_features_in_ = np.asarray(X).shape[1]; return self
    def predict_proba(self, X):
        n = np.asarray(X).shape[0]; k = len(self.classes_)
        if k == 2: return np.column_stack([np.full(n, 1-self.c), np.full(n, self.c)])
        return np.full((n, k), 1.0/k)
    def predict(self, X): return self.predict_proba(X).argmax(1)

# Oracle learners. Layouts read by p00: g sees [W]; pi, qz and the missing-outcome Q see
# [A, W]; the CDE outcome learner sees [A, W, Z].
class _Oracle(BaseEstimator, ClassifierMixin):
    def __init__(self, which="Q", wrong=0.0): self.which = which; self.wrong = wrong
    def fit(self, X, y, sample_weight=None):
        self.classes_ = np.unique(y); self.n_features_in_ = np.asarray(X).shape[1]; return self
    def _p(self, X):
        X = np.asarray(X, float)
        if self.which == "g": p = g_true(X[:, :P])
        elif self.which == "pi": p = pi_true(X[:, 0], X[:, 1:1+P])
        elif self.which == "qz": p = qz_true(X[:, 0], X[:, 1:1+P])
        elif self.which == "Q": p = Q_bin(X[:, 0], X[:, 1:1+P])
        elif self.which == "Qz": p = Q_bin(X[:, 0], X[:, 1:1+P], X[:, 1+P])
        if self.wrong: p = expit(logit(p) + self.wrong*np.sin(3*X[:, -1]))
        return p
    def predict_proba(self, X):
        p = self._p(X); return np.column_stack([1-p, p])
    def predict(self, X): return (self._p(X) > .5).astype(int)
def Oracle(which, wrong=0.0): return _Oracle(which, wrong)

from scipy.optimize import brentq
def solve_eps(y, off, h, w=None):
    """Root of sum w*h*(y - expit(off + eps*h)) = 0 (one-dimensional logistic fluctuation)."""
    w = np.ones_like(y) if w is None else w
    f = lambda e: np.sum(w*h*(y - expit(off + e*h)))
    return brentq(f, -20, 20, xtol=1e-15)
