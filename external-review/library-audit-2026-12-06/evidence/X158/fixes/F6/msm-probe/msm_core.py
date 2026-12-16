"""X158-F6 MSM probe: the continuous-dose MSM's targeting step outside the library.

The F2 estimand: beta = argmin_b int_{d1}^{dK} E_W (Q(a, W) - phi(a)'b)^2 da, phi = (1, a),
uniform h, identity link (``MSM.linear(doses=(d1, dK))``), on the A1 alarm law
(A | W ~ N(2.5 + 0.6 W1 - 0.5 W2, 1), binary Y with logistic Q).  The quadrature is the
library's coarse rule (``msm_rule``: GL4 per piece, breaks at the doses and the default
density bins' edges and centres).

Three estimators from one oracle Q and one density g:
- ``cur``: the library's submodel, logit Q* = logit Q + eps' H, H = phi(a) 1{a in I} / g(a|W)
  at the observed dose and phi(a_j) / g(a_j|W) at the nodes; Newton to the score's zero.
- ``wtd``: the weighted variant, logit Q* = logit Q + eps' phi(a) (1{A in I} at the row),
  row weights 1 / g(A|W) in the score; the same EIF score equation, solved.
- ``os``: the one-step from the initial Q.
Each reports beta and the IC-based SE (ddof=1), IC = M^-1 [H (Y - Q*) + sum_j m_j phi_j (Q*_j - phi_j' beta)].
"""
from __future__ import annotations

import os
import sys

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

WT = "/tmp/claude-0/f6-msm/wt"
sys.path[:0] = [WT + "/src", WT]
sys.path.append("/home/user/cleverly-tmle")  # so law.py does not put the main checkout first
sys.path.insert(2, "/home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06/evidence/X158/studies/a1")

import numpy as np  # noqa: E402
from scipy.special import expit, logit  # noqa: E402

import cleverly  # noqa: E402

assert cleverly.__file__.startswith(WT), cleverly.__file__
import law as LW  # noqa: E402
import truths as T  # noqa: E402
from cleverly.dose_response import composite_rule, density_breaks  # noqa: E402
from cleverly.learners.density import bin_edges, default_density_bins  # noqa: E402

INTERVALS = {"tail": (1.5, 4.0), "interior": (1.5, 3.5)}
NODES_PER_PIECE = 4
ALPHA = 0.9995  # the library's default bound on targeted predictions (shrink_probabilities)


def shrink(p):
    return np.clip(p, 1.0 - ALPHA, ALPHA)


def phi(a):
    a = np.asarray(a, dtype=float)
    return np.stack([np.ones_like(a), a], axis=-1)


def truth(interval):
    """Integral truth: GL 64 on [d1, dK] x GH 80 over W1 x the two W2 values."""
    lo, hi = interval
    x, wq = np.polynomial.legendre.leggauss(64)
    a = 0.5 * (hi - lo) * x + 0.5 * (hi + lo)
    da = 0.5 * (hi - lo) * wq
    gx, gw = np.polynomial.hermite_e.hermegauss(80)
    gw = gw / gw.sum()
    theta = sum(p * (LW.Qf(a[:, None], gx[None, :], w2) @ gw) for w2, p in ((0.0, 0.6), (1.0, 0.4)))
    P = phi(a)
    return np.linalg.solve(P.T @ (da[:, None] * P), P.T @ (da * theta))


def rule(a, interval):
    """The library's coarse rule (``msm_rule``): doses plus the default bins' edges and centres."""
    edges = bin_edges(a, default_density_bins(a.size))
    breaks = np.concatenate([np.asarray(interval, float), density_breaks(edges)])
    return composite_rule(interval[0], interval[1], breaks, NODES_PER_PIECE)


def _newton(lq, cov, y, wrow, max_iter=200):
    """Solve Pn[wrow cov (Y - expit(lq + cov eps))] = 0: Newton with step halving on the
    weighted log-likelihood (concave, so its stationary point is the unique root)."""
    def loglik(e):
        eta = lq + cov @ e
        return np.mean(wrow * (y * eta - np.logaddexp(0.0, eta)))
    eps = np.zeros(cov.shape[1])
    ll = loglik(eps)
    for _ in range(max_iter):
        f = expit(lq + cov @ eps)
        s = (wrow[:, None] * cov * (y - f)[:, None]).mean(0)
        if np.max(np.abs(s)) < 1e-14:
            break
        J = np.einsum("i,ip,iq->pq", wrow * f * (1 - f), cov, cov) / y.size
        step = np.linalg.lstsq(J, s, rcond=None)[0]
        t = 1.0
        while t > 1e-12:
            cand = eps + t * step
            lc = loglik(cand)
            if lc >= ll - 1e-15 * abs(ll):
                break
            t *= 0.5
        eps, ll = cand, lc
    f = expit(lq + cov @ eps)
    _newton.last_score = float(np.max(np.abs((wrow[:, None] * cov * (y - f)[:, None]).mean(0))))
    return eps


def estimators(y, a, q_obs, q_nodes, g_obs, g_nodes, nodes, mass, interval):
    """``cur``, ``wtd``, ``os``: each (beta, se, extra)."""
    n = y.size
    lo, hi = interval
    inside = ((a >= lo) & (a <= hi)).astype(float)
    P_obs = phi(a) * inside[:, None]                          # (n, p)  h phi(A) 1{A in I}
    P_nod = phi(nodes)                                        # (K, p)
    Mq = P_nod.T @ (mass[:, None] * P_nod)                    # (p, p)
    Minv = np.linalg.inv(Mq)
    inv_g = np.divide(1.0, g_obs, out=np.zeros(n), where=g_obs > 0)
    H_obs = P_obs * inv_g[:, None]

    def finish(qs_obs, qs_nodes):
        beta = Minv @ (P_nod.T @ (mass * qs_nodes.mean(0)))
        m = P_nod @ beta                                      # (K,)
        resid_nodes = (qs_nodes - m[None, :]) @ (mass[:, None] * P_nod)   # (n, p)
        ic = (H_obs * (y - qs_obs)[:, None] + resid_nodes) @ Minv.T
        return beta, ic.std(0, ddof=1) / np.sqrt(n), ic

    out = {}
    q_obs = shrink(q_obs); q_nodes = shrink(q_nodes)
    lq_obs = logit(q_obs)
    lq_nod = logit(q_nodes)
    def target(cov_obs, node_shift, wrow):
        """The library's iterative loop: solve eps from the current (shrunk) predictions,
        move rows and nodes, shrink to [1 - alpha, alpha], repeat until the score on the
        shrunk rows is zero (``apply_logistic``; one pass unless a row pins)."""
        cur_o, cur_n = q_obs, q_nodes
        total = np.zeros(cov_obs.shape[1]); it = 0
        for it in range(1, 101):
            e = _newton(logit(cur_o), cov_obs, y, wrow)
            total += e
            cur_o = shrink(expit(logit(cur_o) + cov_obs @ e))
            cur_n = shrink(expit(logit(cur_n) + node_shift(e)))
            sc = float(np.max(np.abs((wrow[:, None] * cov_obs * (y - cur_o)[:, None]).mean(0))))
            if sc < 1e-12:
                break
        return cur_o, cur_n, dict(eps=total.tolist(), score=sc, outer=it)

    # (a) current: covariate h phi / g at rows and nodes, unit row weights
    H_nod = P_nod[None, :, :] / g_nodes[:, :, None]           # (n, K, p)
    qs_obs, qs_nod, info = target(H_obs, lambda e: np.einsum("ikp,p->ik", H_nod, e), np.ones(n))
    edge = (qs_nod <= (1 - ALPHA) * 1.000001) | (qs_nod >= ALPHA * 0.999999)
    lin = np.einsum("ikp,p->ik", H_nod, np.asarray(info["eps"]))
    b, se, _ = finish(qs_obs, qs_nod)
    out["cur"] = (b, se, dict(info, maxH=float(np.abs(H_nod).max()), maxHobs=float(np.abs(H_obs).max()),
                              pinned=float(edge.mean()), pinned_mass=float(np.mean(edge @ mass)),
                              max_shift=float(np.abs(lin).max())))
    # (b) weighted: covariate h phi (bounded), row weights 1/g(A|W)
    qs_obs, qs_nod, info = target(P_obs, lambda e: (P_nod @ e)[None, :], inv_g)
    b, se, _ = finish(qs_obs, qs_nod)
    out["wtd"] = (b, se, info)
    # (c) one-step from the initial Q
    b0 = Minv @ (P_nod.T @ (mass * q_nodes.mean(0)))
    m = P_nod @ b0
    ic = (H_obs * (y - q_obs)[:, None] + (q_nodes - m[None, :]) @ (mass[:, None] * P_nod)) @ Minv.T
    out["os"] = (b0 + ic.mean(0), ic.std(0, ddof=1) / np.sqrt(n), {})
    return out


def oracle_q(frame, a):
    w1 = frame["W1"].to_numpy(); w2 = frame["W2"].to_numpy()
    if np.ndim(a) == 1:
        return LW.Qf(a, w1, w2)
    return LW.Qf(a, w1[:, None], w2[:, None])


def true_g(frame):
    w1 = frame["W1"].to_numpy(); w2 = frame["W2"].to_numpy()
    return lambda a: (T.g_alarm(a, w1, w2, LW.ALARM_B) if np.ndim(a) <= 1
                      else T.g_alarm(a, w1[:, None], w2[:, None], LW.ALARM_B))
