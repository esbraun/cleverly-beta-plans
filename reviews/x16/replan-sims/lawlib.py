"""Candidate laws for X16 rev 2.2 and a numpy TMLE along a lasso path."""
import numpy as np
from scipy.special import expit, logit
from sklearn.linear_model import LogisticRegression
from cleverly.learners._l1_logistic import penalty_path, default_penalty_grid

GB = (0.025, 0.975)


def law_b1(n, rng, P):
    w = rng.standard_normal((n, 4))
    lg = P.get("b0", 0.0) + P["b1"] * w[:, 0] + P["b2"] * w[:, 1] + P["b3"] * w[:, 2] + P.get("b4", 0.0) * w[:, 3]
    g = expit(lg)
    a = (rng.uniform(size=n) < g).astype(float)

    def m(aa):
        lin = (P["c0"] + P["ca"] * aa + P["c2"] * w[:, 1] + P["c3"] * w[:, 2]
               + P["cia"] * aa * w[:, 2] + P["c4"] * w[:, 3]
               + P["q2"] * (w[:, 1] ** 2 - 1) + P.get("q3", 0.0) * (w[:, 2] ** 2 - 1)
               + P.get("i23", 0.0) * w[:, 1] * w[:, 2])
        return expit(lin)

    m1, m0 = m(1.0), m(0.0)
    y = (rng.uniform(size=n) < np.where(a == 1, m1, m0)).astype(float)
    return w, a, y, m1, m0, g


def truth(lawf, P, n=4_000_000, seed=99):
    rng = np.random.default_rng(seed)
    w, a, y, m1, m0, g = lawf(n, rng, P)
    return float(np.mean(m1 - m0)), g


def glm_q(w, a, y):
    X = np.column_stack([a, w])
    f = LogisticRegression(C=1e10, max_iter=5000, tol=1e-10).fit(X, y)
    q1 = f.predict_proba(np.column_stack([np.ones_like(a), w]))[:, 1]
    q0 = f.predict_proba(np.column_stack([np.zeros_like(a), w]))[:, 1]
    return q0, q1


def fluct(y, a, q0, q1, g):
    """Two-column logistic fluctuation; returns targeted q0,q1 and psi."""
    g = np.clip(g, *GB)
    h1 = a / g
    h0 = (1 - a) / (1 - g)
    qa = np.where(a == 1, q1, q0)
    off = logit(np.clip(qa, 1e-9, 1 - 1e-9))
    eps = np.zeros(2)
    H = np.column_stack([h0, h1])
    for _ in range(50):
        p = expit(off + H @ eps)
        grad = H.T @ (y - p)
        hess = (H * (p * (1 - p))[:, None]).T @ H
        step = np.linalg.solve(hess + 1e-12 * np.eye(2), grad)
        eps += step
        if np.max(np.abs(step)) < 1e-12:
            break
    q1s = expit(logit(np.clip(q1, 1e-9, 1 - 1e-9)) + eps[1] / g)
    q0s = expit(logit(np.clip(q0, 1e-9, 1 - 1e-9)) + eps[0] / (1 - g))
    qas = np.where(a == 1, q1s, q0s)
    loss = -np.mean(y * np.log(qas) + (1 - y) * np.log(1 - qas))
    psi = float(np.mean(q1s - q0s))
    d = (a / g - (1 - a) / (1 - g)) * (y - qas) + q1s - q0s - psi
    return q0s, q1s, psi, loss, d


def lasso_g(w, a, lambdas):
    fits = penalty_path(w, a.astype(int), None, list(lambdas))
    return [f.predict_proba(w)[:, 1] if hasattr(f, "predict_proba") else None for f in fits]
