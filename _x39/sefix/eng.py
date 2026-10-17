"""SE-fix pilot engine: the rev-4 numpy LTMLE (``_x39/rev4/engine.py``) on a drawn sample.

A sample is a frame with weight p_i = c_i / n.  The original sample has c_i = 1; a nonparametric
bootstrap resample has multinomial counts c_i, which gives exactly the point estimate of the
resampled data set (every equation is a weighted sum over rows).  The node regressions are
warm-started from the original fit, which changes no solution (IRLS to 1e-12).

``check.py`` validates estimate and IC standard error against ``cleverly`` (stored pilot fits).
"""
from __future__ import annotations

import sys

import numpy as np
from scipy.special import expit, logit

sys.path.insert(0, "/home/claude/cleverly-beta-plans/_x39/rev4")
import engine as E  # noqa: E402


def irls(X, z, wt, beta0=None, tol=1e-12, max_iter=100):
    if beta0 is None:
        beta = np.zeros(X.shape[1])
        mu = np.clip(np.average(z, weights=wt), 1e-8, 1 - 1e-8)
        beta[0] = np.log(mu / (1 - mu))
    else:
        beta = beta0.copy()
    for _ in range(max_iter):
        f = expit(X @ beta)
        v = np.clip(f * (1 - f), 1e-12, None)
        grad = X.T @ (wt * (z - f))
        H = (X * (wt * v)[:, None]).T @ X
        step = np.linalg.solve(H, grad)
        beta = beta + step
        if np.max(np.abs(step)) < tol:
            break
    return beta


class Plan(E.Estimator):
    """One plan's LTMLE on a sample frame; ``refit(p)`` reruns with weights p (sums to 1)."""

    def __init__(self, fr, name):
        super().__init__(fr, name, "glm", targeted=True)
        self.beta0 = {}
        # restrict every node to its followers once
        self.Xf = {t: self.X[t][self.fol[t]] for t in range(1, self.K + 1)}

    def run(self, p, warm=True, keep=False):
        fr = self.fr
        z = fr.Y
        n = fr.n
        betas, epss, parts = {}, {}, {}
        for t in range(self.K, 0, -1):
            F = self.fol[t]
            b0 = self.beta0.get(t) if warm else None
            pf = p[F]
            if pf.sum() <= 0:
                raise RuntimeError("no followers")
            beta = irls(self.Xf[t], z[F], pf, b0)
            Qobs = expit(self.X[t] @ beta) if t not in self.pol else None
            if t in self.pol:
                Qa = np.column_stack([expit(Xa @ beta) for Xa in self.Xa[t]])
                Qobs = Qa[np.arange(n), fr.A[t]]
            off = logit(np.clip(Qobs[F], 1e-15, 1 - 1e-15))
            eps = E.solve_eps(off, z[F], pf * self.H[t][F])
            if t in self.pol:
                Qsa = expit(logit(np.clip(Qa, 1e-15, 1 - 1e-15)) + eps)
                carried = np.sum(self.qt[t] * Qsa, axis=1)
            else:
                carried = expit(logit(np.clip(Qobs, 1e-15, 1 - 1e-15)) + eps)
            Qsobs = expit(logit(np.clip(Qobs, 1e-15, 1 - 1e-15)) + eps)
            betas[t], epss[t] = beta, eps
            parts[t] = (z, Qsobs)
            z = carried
        psi = float(np.sum(p * z))
        D = z - psi
        for t in range(1, self.K + 1):
            zz, Qsobs = parts[t]
            D = D + self.H[t] * (zz - Qsobs)
        if keep:
            self.beta0 = betas
            self.eps = epss
        return psi, D


def sample_frame(df, K, m):
    d = df.copy()
    d["w"] = 1.0
    return E.Frame(d, K, m)


def se_of(p, D, n):
    mu = np.sum(p * D)
    return float(np.sqrt(max(np.sum(p * (D - mu) ** 2), 0.0) / n))
