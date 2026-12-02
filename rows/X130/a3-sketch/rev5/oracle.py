"""Shared pieces for the rev A3-5 probes: oracle learners and per-fit nuisance diagnostics.

Set CLEVERLY_TMLE to a cleverly-tmle checkout at d816db67. Imports the pilot's core.py.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "a3-pilot"))
import core  # noqa: E402  (pins threads, imports cleverly from CLEVERLY_TMLE)
import numpy as np  # noqa: E402
from sklearn.base import BaseEstimator, ClassifierMixin  # noqa: E402

L = core.L
SLOPE = core.D.SLOPE


def _wb(X):
    X = np.asarray(X, dtype=float)
    return X[:, 0:4], X[:, 4:6]


class OracleG(ClassifierMixin, BaseEstimator):
    """The true propensity of the study laws (columns W1..W4, B1, B2)."""

    def fit(self, X, y):
        self.classes_ = np.array([0.0, 1.0])
        return self

    def predict_proba(self, X):
        w, b = _wb(X)
        p = L.propensity(w, b)
        return np.column_stack([1 - p, p])


class OracleQ(ClassifierMixin, BaseEstimator):
    """L2's true outcome mean (columns A, W1..W4, B1, B2)."""

    def fit(self, X, y):
        self.classes_ = np.array([0.0, 1.0])
        return self

    def predict_proba(self, X):
        X = np.asarray(X, dtype=float)
        a, w, b = X[:, 0], X[:, 1:5], X[:, 5:7]
        p = np.where(a == 1, L.outcome_mean("L2", 1.0, w, b, slope=SLOPE),
                     L.outcome_mean("L2", 0.0, w, b, slope=SLOPE))
        return np.column_stack([1 - p, p])


def nuisances(res):
    nu = res.nuisance
    sc = nu.scaler
    q1 = sc.lower + sc.range * np.asarray(nu.outcome.arms[1.0], dtype=float)
    q0 = sc.lower + sc.range * np.asarray(nu.outcome.arms[0.0], dtype=float)
    lo, hi = res.config.g_bounds
    g = np.clip(np.asarray(nu.propensity.arm(1.0), dtype=float), lo, hi)
    return q1, q0, g


def diagnose(frame, res, law="L2"):
    """Second-order remainder and nuisance errors of one fit, against the true law."""
    w = frame[list(L.COVARIATES)].to_numpy()[:, 0:4]
    b = frame[list(L.COVARIATES)].to_numpy()[:, 4:6]
    g0 = L.propensity(w, b)
    Q1 = L.outcome_mean(law, 1.0, w, b, slope=SLOPE)
    Q0 = L.outcome_mean(law, 0.0, w, b, slope=SLOPE)
    q1, q0, g = nuisances(res)
    dg = g - g0
    r2 = float(np.mean(dg * ((q1 - Q1) / g + (q0 - Q0) / (1 - g))))
    return dict(
        r2=r2,
        plugin=float(np.mean(q1 - q0)),
        rmse_g=float(np.sqrt(np.mean(dg**2))),
        rmse_q1=float(np.sqrt(np.mean((q1 - Q1) ** 2))),
        rmse_q0=float(np.sqrt(np.mean((q0 - Q0) ** 2))),
        oracle_aipw=float(np.mean(Q1 - Q0)),
    )


def efficient_sd(law="L2", n=4000, m=2_000_000, seed=1):
    """The efficient influence function's SD over sqrt(n), by Monte Carlo on the true law."""
    rng = np.random.default_rng(seed)
    w = rng.standard_normal((m, 4))
    b = rng.integers(0, 2, size=(m, 2)).astype(float)
    g = L.propensity(w, b)
    Q1 = L.outcome_mean(law, 1.0, w, b, slope=SLOPE)
    Q0 = L.outcome_mean(law, 0.0, w, b, slope=SLOPE)
    psi = L.truth(law, slope=SLOPE)
    var = np.mean((Q1 - Q0 - psi) ** 2 + Q1 * (1 - Q1) / g + Q0 * (1 - Q0) / (1 - g))
    return float(np.sqrt(var / n))
