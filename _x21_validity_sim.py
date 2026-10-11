"""Independent validity simulation for X21 (AdaptiveIPTW). Verifier probe, not evidence.

Written from scratch (it does not reuse the reviewers' probes). It runs the targeted IPTW as
drtmle 1.1.2 `adaptive_iptw` defines it (`R/adaptive_iptw.R`, `R/fluctuate.R`):

  * initial g_n truncated below at tolg = 0.01 (`estimateG`, `g[g < tolg] <- tolg`);
  * Qr_n: GLM of Y on a fixed basis of g_n among rows with A = 1 (`estimateQrn`, `glm_Qr`);
    here a logistic GLM on (1, l, l^2, l^3), l = logit(g_n);
  * one-step `iptw_os`: psi_n - P_n Qr_n/g_n (A - g_n), curve AY/g_n - Qr_n/g_n (A - g_n);
  * TMLE `iptw_tmle`: logistic fluctuation `A ~ -1 + offset(trimLogit(g, tolg)) + H1`,
    H1 = Qr/g, predictions truncated below at tolg, Qr refitted on g*, repeated until
    |P_n Qr*/g* (A - g*)| <= tolIC = 1/n (maxIter raised from drtmle's default 2 to 25 so that
    the score equation is solved; drtmle stops at 2);
  * SE = sd(curve)/sqrt(n) with the curve AY/g* - psi* - Qr*/g* (A - g*) (drtmle `cov.t`).

Target: E Y(1). W = (W1, W2) iid N(0, 1). True mechanism g0 = expit(0.6 W1 + 0.3 W2).
  law L1 : Q(1, W) = expit(-0.2 - 1.0 W1 + 2.0 W2)   (Q is NOT a function of g0)
  law L0 : Q(1, W) = expit(0.1 + 1.5 (0.6 W1 + 0.3 W2))  (Q IS a function of g0: H1 control)

Mechanism learners (all built on one draw):
  known : g0 itself (H2: g_n = g0)
  glm   : logistic MLE on (1, W1, W2), correctly specified (part a)
  lsb   : glm with logit offset delta_n * W2, delta_n = n^(-1/3) (level-set breaking, part b)
  lsp   : expit((1 + delta_n) * glm logit) (level-set preserving w.r.t. the fitted GLM, control)

For `glm` the script also reports a projected SE: the Theorem 1 curve minus its empirical
least-squares projection on the GLM score columns X (A - g_n). This is the standard
estimated-nuisance (M-estimation) correction, reported only to show where the gap comes from.

Population predictions use Gauss-Hermite quadrature on the rotated coordinates
(u, v) with u = a'W/|a|, v orthogonal, so Qr0(u) = E[Q | u] is an exact inner sum.
"""

from __future__ import annotations

import os

os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import sys
import time
from multiprocessing import Pool

import numpy as np
from scipy.special import expit, logit

A_G = np.array([0.6, 0.3])
TOLG = 0.01
MAXITER = 25
KAPPA = 1.0
LAWS = ("L1", "L0")
LEARNERS = ("known", "glm", "lsb", "lsp")
FORMS = ("tmle", "os")


def q1(law, w1, w2):
    if law == "L1":
        return expit(-0.2 - 1.0 * w1 + 2.0 * w2)
    return expit(0.1 + 1.5 * (A_G[0] * w1 + A_G[1] * w2))


# ------------------------------------------------------------------ population quantities
def population(law, nodes=160):
    x, w = np.polynomial.hermite_e.hermegauss(nodes)
    w = w / np.sqrt(2 * np.pi)
    s = np.linalg.norm(A_G)
    a = A_G / s
    b = np.array([-a[1], a[0]])
    U, V = np.meshgrid(x, x, indexing="ij")
    M = np.outer(w, w)
    W1 = U * a[0] + V * b[0]
    W2 = U * a[1] + V * b[1]
    g = expit(s * U)
    Q = q1(law, W1, W2)
    Qr = (Q * w[None, :]).sum(axis=1, keepdims=True) * np.ones_like(Q)  # E[Q | u]
    psi = float((M * Q).sum())
    var_th1 = float((M * ((Q * (1 - Q) + (Q - Qr) ** 2) / g + 2 * (Q - Qr) * (Qr - psi) + (Qr - psi) ** 2)).sum())
    var_eff = float((M * (Q * (1 - Q) / g + (Q - psi) ** 2)).sum())
    X = np.stack([np.ones_like(W1), W1, W2], axis=-1)
    c = np.einsum("ij,ijk->k", M * (Q - Qr) * (1 - g), X)
    info = np.einsum("ij,ijk,ijl->kl", M * g * (1 - g), X, X)
    var_true = var_th1 - c @ np.linalg.solve(info, c)
    b_h = float((M * (Q - Qr) * (1 - g) * W2).sum())  # remainder slope for logit offset delta * W2
    l2_q_qr = float(np.sqrt((M * (Q - Qr) ** 2).sum()))
    return dict(psi=psi, sd_th1=np.sqrt(var_th1), sd_true=np.sqrt(var_true), sd_eff=np.sqrt(var_eff), b_h=b_h,
                l2=l2_q_qr)


# ------------------------------------------------------------------ estimators
def fit_logistic(X, y, offset=None, maxit=100):
    beta = np.zeros(X.shape[1])
    off = 0.0 if offset is None else offset
    for _ in range(maxit):
        p = expit(X @ beta + off)
        wt = p * (1 - p)
        step = np.linalg.solve((X * wt[:, None]).T @ X + 1e-12 * np.eye(X.shape[1]), X.T @ (y - p))
        beta += step
        if np.max(np.abs(step)) < 1e-10:
            break
    return beta


def qr_fit(I, Y, g):
    lg = logit(np.clip(g, 1e-9, 1 - 1e-9))
    B = np.column_stack([np.ones_like(lg), lg, lg**2, lg**3])
    rows = I == 1
    beta = fit_logistic(B[rows], Y[rows])
    return expit(B @ beta)


def fluctuate(I, g, H):
    off = logit(np.clip(g, TOLG, 1 - TOLG))  # SuperLearner::trimLogit(g, tolg)
    eps = 0.0
    for _ in range(100):
        p = expit(off + eps * H)
        grad = np.sum(H * (I - p))
        hess = np.sum(H**2 * p * (1 - p))
        step = grad / hess
        eps += step
        if abs(step) < 1e-12:
            break
    out = expit(off + eps * H)
    out[out < TOLG] = TOLG
    return out


def adaptive_iptw(I, Y, g_init):
    n = I.size
    g = g_init.copy()
    g[g < TOLG] = TOLG
    Qr = qr_fit(I, Y, g)
    psi_n = np.mean(I * Y / g)
    d_os = I * Y / g - psi_n - Qr / g * (I - g)
    psi_os = psi_n - np.mean(Qr / g * (I - g))
    gs, Qrs = g, Qr
    score = np.inf
    ct = 0
    while abs(score) > 1.0 / n and ct < MAXITER:
        ct += 1
        gs = fluctuate(I, gs, Qrs / gs)
        Qrs = qr_fit(I, Y, gs)
        score = np.mean(Qrs / gs * (I - gs))
    psi_t = np.mean(I * Y / gs)
    d_t = I * Y / gs - psi_t - Qrs / gs * (I - gs)
    return psi_t, d_t, psi_os, d_os, abs(score) <= 1.0 / n


def sd(v):
    return float(np.std(v, ddof=1))


def replicate(args):
    law_id, n, r = args
    law = LAWS[law_id]
    rng = np.random.default_rng(np.random.SeedSequence([20261007, law_id, n, r]))
    w1 = rng.standard_normal(n)
    w2 = rng.standard_normal(n)
    lin0 = A_G[0] * w1 + A_G[1] * w2
    I = (rng.uniform(size=n) < expit(lin0)).astype(float)
    Y = np.where(I == 1, rng.uniform(size=n) < q1(law, w1, w2), rng.uniform(size=n) < 0.5).astype(float)
    X = np.column_stack([np.ones(n), w1, w2])
    lin = X @ fit_logistic(X, I)
    delta = KAPPA * n ** (-1.0 / 3.0)
    lins = {"known": lin0, "glm": lin, "lsb": lin + delta * w2, "lsp": (1 + delta) * lin}
    out = []
    root = np.sqrt(n)
    for li, name in enumerate(LEARNERS):
        g = expit(lins[name])
        psi_t, d_t, psi_os, d_os, conv = adaptive_iptw(I, Y, g)
        row = [psi_t, sd(d_t) / root, psi_os, sd(d_os) / root, float(conv)]
        if name == "glm":
            S = X * (I - g)[:, None]
            for d in (d_t, d_os):
                resid = d - S @ np.linalg.lstsq(S, d, rcond=None)[0]
                row.append(sd(resid) / root)
        else:
            row += [np.nan, np.nan]
        out.append(row)
    return law_id, n, r, np.array(out)


def main():
    R = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
    ns = (1000, 4000, 16000, 64000)
    procs = 4
    t0 = time.time()
    print(f"X21 validity simulation (verifier). R = {R} per (law, n) for n <= 16,000 and R/4 at 64,000; {procs} processes; tolg {TOLG}; "
          f"tolIC 1/n; maxIter {MAXITER}; delta_n = {KAPPA} n^(-1/3)")
    pops = {law: population(law) for law in LAWS}
    print("== population (Gauss-Hermite 160 x 160)")
    for law, p in pops.items():
        print(f"  {law}: psi0 {p['psi']:.6f}, L2(Q - Qr) {p['l2']:.4f}, SD Theorem 1 curve {p['sd_th1']:.4f}, "
              f"SD true curve under glm {p['sd_true']:.4f}, predicted SE ratio {p['sd_th1'] / p['sd_true']:.4f}, "
              f"efficient SD {p['sd_eff']:.4f}, b_h {p['b_h']:+.5f}")
        for n in ns:
            delta = KAPPA * n ** (-1 / 3)
            pred = -delta * p["b_h"] * np.sqrt(n) / p["sd_true"]
            print(f"    n={n:>6d}: delta_n {delta:.4f}, predicted lsb bias / SD (first order) {pred:+.3f}")
    reps = {n: (R if n <= 16000 else R // 4) for n in ns}
    print(f"replicates per (law, n): {reps}")
    tasks = [(li, n, r) for li in range(len(LAWS)) for n in ns for r in range(reps[n])]
    res = {}
    with Pool(procs) as pool:
        for law_id, n, r, arr in pool.imap_unordered(replicate, tasks, chunksize=8):
            res.setdefault((law_id, n), []).append(arr)
    print(f"== Monte Carlo ({time.time() - t0:.0f} s)")
    print("  columns: bias/SD = (mean - psi0)/empirical SD; ratio = mean SE / empirical SD; cover = 95% Wald "
          "coverage (MC SE about 0.005); conv = share with |score| <= 1/n")
    for li, law in enumerate(LAWS):
        psi0 = pops[law]["psi"]
        for n in ns:
            A = np.stack(res[(li, n)])  # (R, learners, cols)
            for lj, name in enumerate(LEARNERS):
                for fi, form in enumerate(FORMS):
                    est = A[:, lj, 2 * fi]
                    se = A[:, lj, 2 * fi + 1]
                    e_sd = est.std(ddof=1)
                    cover = np.mean(np.abs(est - psi0) <= 1.96 * se)
                    line = (f"  {law} n={n:>6d} {name:5s} {form:4s}: bias/SD {(est.mean() - psi0) / e_sd:+.3f}, "
                            f"sqrt(n) SD {e_sd * np.sqrt(n):.4f}, ratio {se.mean() / e_sd:.3f}, cover {cover:.3f}")
                    if fi == 0:
                        line += f", conv {A[:, lj, 4].mean():.3f}"
                    if name == "glm":
                        pse = A[:, lj, 5 + fi]
                        pc = np.mean(np.abs(est - psi0) <= 1.96 * pse)
                        line += f" | projected SE ratio {pse.mean() / e_sd:.3f}, cover {pc:.3f}"
                    print(line)
    print(f"total {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
