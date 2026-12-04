"""Analytic population-limit engine for the reassignment plasmode (X130 A3, binary research).

For one real sample S, a generated propensity e and an imputation (unit means m_{ai}), it computes
each pipeline's population limit on the reassignment law (expected-likelihood fits over A~ ~ Bern(e)
and the flips), targets it (two-dimensional arm-level fluctuation, solved at the limit), and returns
per estimand: the conditional bias Rem2_n / s (the predicted bias reading), the conditional SD s
(influence-curve variance over assignment and flips), U_n / s^2 (the review's frozen widening), and
the plug-in (outcome-only) bias.

Pipelines (limits):
  P-mis : main-terms logistic Q (C=1) on (A, W), main-terms logistic g (C=1).
  P-qg  : L1-basis logistic Q (C=100), main-terms g.
  P-ok* : Q = the generated surface M_a(W) (an ideal outcome learner), g = pairwise logistic (C=100).
  P-ok2*: Q = M, g = shallow HGB (depth 2, 100 iterations, leaf 40), fitted to the expected labels.
"""
from __future__ import annotations

import os
import sys
import warnings

sys.path.insert(0, os.environ.get("CLEVERLY_TMLE", "/home/user/cleverly-tmle"))
import numpy as np
from scipy import optimize
from scipy.special import expit, logit
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler

from tests.studies import _learner_assessment_laws as L

warnings.simplefilter("ignore")
COLS = list(L.COVARIATES)


def bound(n):
    return 5 / (np.sqrt(n) * np.log(n))


def pairwise(C=100.0):
    return make_pipeline(StandardScaler(), PolynomialFeatures(2, interaction_only=True, include_bias=False),
                         LogisticRegression(C=C, max_iter=5000))


# ---------------------------------------------------------------- generated propensity

def crossfit_e(X, A, seed, kind="pairwise", K=10):
    p = np.empty(len(A))
    for tr, te in StratifiedKFold(K, shuffle=True, random_state=seed).split(X, A):
        if kind == "pairwise":
            m = pairwise()
        elif kind == "main":
            m = LogisticRegression(max_iter=2000)
        elif kind == "hgb":
            m = HistGradientBoostingClassifier(early_stopping=True, random_state=seed)
        m.fit(X[tr], A[tr])
        p[te] = m.predict_proba(X[te])[:, 1]
    return p


# ---------------------------------------------------------------- reference outcome fits

def reference_fits(X, A, Y, e, seed, K=10):
    """Out-of-fold HGB arm means q (n, 2) and the AIPW arm means (P0, P1)."""
    q = np.empty((len(A), 2))
    for tr, te in StratifiedKFold(K, shuffle=True, random_state=seed + 1).split(X, A):
        for a in (0, 1):
            idx = tr[A[tr] == a]
            m = HistGradientBoostingClassifier(random_state=seed).fit(X[idx], Y[idx].astype(int))
            q[te, a] = m.predict_proba(X[te])[:, 1]
    p1 = float(np.mean(q[:, 1] + A * (Y - q[:, 1]) / e))
    p0 = float(np.mean(q[:, 0] + (1 - A) * (Y - q[:, 0]) / (1 - e)))
    return q, p0, p1


# ---------------------------------------------------------------- imputations

def coupling(y, p_obs, p_other):
    """Mean of the other arm's outcome under the rank-preserving latent coupling."""
    p_obs = np.clip(p_obs, 1e-4, 1 - 1e-4)
    p_other = np.clip(p_other, 1e-4, 1 - 1e-4)
    return np.where(y == 1, np.minimum(p_other, p_obs) / p_obs,
                    np.maximum(p_other - p_obs, 0) / (1 - p_obs))


def unit_means(kind, A, Y, ref=None, cpl=None):
    n = len(A)
    m = np.empty((n, 2))
    if kind == "null":
        m[:, 0] = Y; m[:, 1] = Y
        return m
    if kind == "plan":
        p0, p1 = ref
        if p1 >= p0:
            ratio, up = p0 / p1, (p1 - p0) / (1 - p0)
            m[:, 1] = np.where(A == 1, Y, Y + (1 - Y) * up)
            m[:, 0] = np.where(A == 1, Y * ratio, Y)
        else:
            ratio, up = p1 / p0, (p0 - p1) / (1 - p1)
            m[:, 0] = np.where(A == 0, Y, Y + (1 - Y) * up)
            m[:, 1] = np.where(A == 0, Y * ratio, Y)
        return m
    if kind == "latent":
        # cpl: (n, 2) arm probabilities used by the coupling
        m[:, 1] = np.where(A == 1, Y, coupling(Y, cpl[:, 0], cpl[:, 1]))
        m[:, 0] = np.where(A == 0, Y, coupling(Y, cpl[:, 1], cpl[:, 0]))
        return m
    raise ValueError(kind)


def surface(kind, mu, g0, ref=None, cpl=None):
    """E[m_{ai} | W_i] over the real (A, Y) given W: the generated law's smooth outcome surface."""
    mu0, mu1 = mu[:, 0], mu[:, 1]
    M = np.empty_like(mu)
    if kind == "null":
        M[:, 0] = M[:, 1] = g0 * mu1 + (1 - g0) * mu0
        return M
    if kind == "plan":
        p0, p1 = ref
        if p1 >= p0:
            ratio, up = p0 / p1, (p1 - p0) / (1 - p0)
            M[:, 1] = g0 * mu1 + (1 - g0) * (mu0 + (1 - mu0) * up)
            M[:, 0] = g0 * mu1 * ratio + (1 - g0) * mu0
        else:
            ratio, up = p1 / p0, (p0 - p1) / (1 - p1)
            M[:, 0] = (1 - g0) * mu0 + g0 * (mu1 + (1 - mu1) * up)
            M[:, 1] = (1 - g0) * mu0 * ratio + g0 * mu1
        return M
    if kind == "latent":
        c0, c1 = cpl[:, 0], cpl[:, 1]
        # arm 1 for real controls: E over Y ~ Bern(mu0) of coupling(Y, c0, c1)
        m1_ctrl = mu0 * coupling(np.ones_like(mu0), c0, c1) + (1 - mu0) * coupling(np.zeros_like(mu0), c0, c1)
        m0_trt = mu1 * coupling(np.ones_like(mu1), c1, c0) + (1 - mu1) * coupling(np.zeros_like(mu1), c1, c0)
        M[:, 1] = g0 * mu1 + (1 - g0) * m1_ctrl
        M[:, 0] = (1 - g0) * mu0 + g0 * m0_trt
        return M
    raise ValueError(kind)


# ---------------------------------------------------------------- pipeline limits

def _expected_logit(F1, F0, w1, w0, t1, t0, model):
    """Fit `model` to fractional responses t with arm weights w by duplicated rows."""
    F = np.vstack([F1, F0, F1, F0])
    y = np.r_[np.ones(len(F1) * 2), np.zeros(len(F1) * 2)]
    w = np.r_[w1 * t1, w0 * t0, w1 * (1 - t1), w0 * (1 - t0)]
    keep = w > 1e-12
    model.fit(F[keep], y[keep], sample_weight=w[keep])
    return model.predict_proba(F1)[:, 1], model.predict_proba(F0)[:, 1]


def fit_g(kind, X, e, lo, seed=0):
    n = len(e)
    XX = np.vstack([X, X]); yy = np.r_[np.ones(n), np.zeros(n)]; ww = np.r_[e, 1 - e]
    if kind == "main":
        mdl = LogisticRegression(max_iter=2000)
    elif kind == "pairwise":
        mdl = pairwise()
    elif kind == "hgb2":
        mdl = HistGradientBoostingClassifier(max_depth=2, max_iter=100, learning_rate=0.1, min_samples_leaf=40,
                                             early_stopping=False, random_state=seed)
    if kind == "pairwise":
        mdl.fit(XX, yy, logisticregression__sample_weight=ww)
    else:
        mdl.fit(XX, yy, sample_weight=ww)
    g = mdl.predict_proba(X)[:, 1]
    return np.clip(g, lo, 1 - lo)


def fit_Q(kind, X, e, m):
    n = len(e)
    if kind == "main":
        F1 = np.column_stack([np.ones(n), X]); F0 = np.column_stack([np.zeros(n), X])
        mdl = LogisticRegression(max_iter=5000)
    elif kind == "basis":
        F1 = L._l1_basis(np.column_stack([np.ones(n), X])); F0 = L._l1_basis(np.column_stack([np.zeros(n), X]))
        mdl = LogisticRegression(C=100.0, max_iter=5000)
    elif kind == "hgb":
        F1 = np.column_stack([np.ones(n), X]); F0 = np.column_stack([np.zeros(n), X])
        mdl = HistGradientBoostingClassifier(early_stopping=False, max_iter=100, random_state=0)
    q1, q0 = _expected_logit(F1, F0, e, 1 - e, m[:, 1], m[:, 0], mdl)
    return np.column_stack([q0, q1])


def target(Q, g, e, m):
    """Arm-level TMLE fluctuation at the limit: logit Q_a + eps_a H_a with H_1 = 1/g, H_0 = 1/(1-g)."""
    out = Q.copy()
    for a, w, H in ((1, e, 1 / g), (0, 1 - e, 1 / (1 - g))):
        lq = logit(np.clip(Q[:, a], 1e-9, 1 - 1e-9))
        f = lambda eps: np.sum(w * H * (m[:, a] - expit(lq + eps * H)))
        lo, hi = -5.0, 5.0
        while f(lo) < 0:
            lo *= 2
        while f(hi) > 0:
            hi *= 2
        eps = optimize.brentq(f, lo, hi, xtol=1e-12)
        out[:, a] = expit(lq + eps * H)
    return out


# ---------------------------------------------------------------- readings

def readings(Q, g, e, m, Qinit=None):
    """Per estimand: bias/s, U/s^2, s, plug-in bias/s (plug-in uses the untargeted Qinit)."""
    n = len(e)
    psi1, psi0 = m[:, 1].mean(), m[:, 0].mean()
    # arm-level conditional remainders, unit terms
    b1 = (e - g) * (m[:, 1] - Q[:, 1]) / g            # Rem for psi_1 (sign: psi(Q)-psi + P D = mean b1)
    b0 = -(e - g) * (m[:, 0] - Q[:, 0]) / (1 - g)     # Rem for psi_0
    # D* pieces for arm levels: D1 = A/g (Y - Q1) + Q1 - psi1(Q)
    # conditional variance over A~ ~ Bern(e) and flips, per unit, for a linear combination c1 D1 + c0 D0
    v1 = m[:, 1] * (1 - m[:, 1]); v0 = m[:, 0] * (1 - m[:, 0])
    r1 = m[:, 1] - Q[:, 1]; r0 = m[:, 0] - Q[:, 0]
    out = {}
    lin = {
        "ate": (1.0, -1.0),
        "arm1": (1.0, 0.0),
        "arm0": (0.0, 1.0),
        "logrr": (1 / psi1, -1 / psi0),
        "logor": (1 / (psi1 * (1 - psi1)), -1 / (psi0 * (1 - psi0))),
    }
    t1 = m[:, 1]; t0 = m[:, 0]
    for name, (c1, c0) in lin.items():
        # D_i | A~=1 = c1 (Y1 - Q1)/g + c1 Q1 + c0 Q0 - const;  | A~=0 = c0 (Y0 - Q0)/(1-g) + ...
        mean_a1 = c1 * r1 / g
        mean_a0 = c0 * r0 / (1 - g)
        var_a1 = c1 ** 2 * v1 / g ** 2
        var_a0 = c0 ** 2 * v0 / (1 - g) ** 2
        Ed = e * mean_a1 + (1 - e) * mean_a0
        Vd = e * (var_a1 + mean_a1 ** 2) + (1 - e) * (var_a0 + mean_a0 ** 2) - Ed ** 2
        s2 = Vd.sum() / n ** 2
        b = c1 * b1 + c0 * b0
        tau = c1 * t1 + c0 * t0
        U = np.sum((tau - tau.mean() + b - b.mean()) ** 2) / n ** 2
        s = np.sqrt(s2)
        rec = dict(bias=float(b.mean() / s), U=float(U / s2), s=float(s))
        if Qinit is not None:
            if name in ("ate", "arm1", "arm0"):
                pl = c1 * (Qinit[:, 1].mean() - psi1) + c0 * (Qinit[:, 0].mean() - psi0)
            elif name == "logrr":
                pl = (np.log(Qinit[:, 1].mean()) - np.log(Qinit[:, 0].mean())) - (np.log(psi1) - np.log(psi0))
            else:
                lo_ = lambda p: np.log(p / (1 - p))
                pl = (lo_(Qinit[:, 1].mean()) - lo_(Qinit[:, 0].mean())) - (lo_(psi1) - lo_(psi0))
            rec["plugin"] = float(pl / s)
        out[name] = rec
    return out


def pipelines_on(X, e, m, M, lo, seed, which=("P-mis", "P-qg", "P-ok", "P-ok2", "P-ref")):
    res = {}
    g_main = fit_g("main", X, e, lo)
    for p in which:
        if p == "P-mis":
            Q = fit_Q("main", X, e, m); g = g_main
        elif p == "P-qg":
            Q = fit_Q("basis", X, e, m); g = g_main
        elif p == "P-ok":
            Q = np.clip(M, 1e-6, 1 - 1e-6); g = fit_g("pairwise", X, e, lo)
        elif p == "P-ok2":
            Q = np.clip(M, 1e-6, 1 - 1e-6); g = fit_g("hgb2", X, e, lo, seed)
        elif p == "P-ref":
            Q = fit_Q("hgb", X, e, m); g = g_main
        Qs = target(Q, g, e, m)
        r = readings(Qs, g, e, m, Qinit=Q)
        r["_rmse_eg"] = float(np.sqrt(np.mean((e - g) ** 2)))
        res[p] = r
    return res
