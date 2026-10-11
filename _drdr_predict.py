"""Population predictions for _drdr_sim.py (own code; verifier probe, not evidence).

1. Paper law check: under Benkeser et al. (2017) Section 5.1 (the registered canonical DR-TMLE
   law), the misspecified main-effects GLMs have W-free limits by symmetry, so Q0 - Qbar is a
   function of g0 (H1) and the conditioning term is identically zero. Checked by fitting the two
   misspecified GLMs on 2e6 draws.
2. Law L, Q wrong (GLM on A, W1), g correct GLM: the influence curve of the estimator is the
   residual of the Theorem 1 curve D = D* - D_A after L2 projection on the GLM score
   X (A - g0). Predicted SE ratio = sd(D) / sd(residual), by Monte Carlo on 4e6 rows with exact
   Qr0 (Gauss-Hermite along g0 level sets).
3. Law L, Q wrong, g = correct GLM + n^(-1/3) W2 logit offset: predicted first-order bias
   R3(n) = P0[(Q0 - Qbar - Qr0)(g0 - g_n)/g0] with g_n = expit(logit g0 + n^(-1/3) W2), divided
   by the true SD (item 2's residual SD) over sqrt(n).
"""

from __future__ import annotations

import numpy as np
from scipy.special import expit, logit

import _drdr_sim as s

rng = np.random.default_rng(20261007)


def paper_law_check(n: int = 2_000_000) -> None:
    w1 = rng.uniform(-2, 2, n)
    w2 = rng.binomial(1, 0.5, n).astype(float)
    lin = -w1 + 2 * w1 * w2
    a = rng.binomial(1, expit(lin)).astype(float)
    y = rng.binomial(1, expit(0.2 * a + lin)).astype(float)
    bq = s._logistic(np.column_stack([a, w1, w2]), y)
    bg = s._logistic(np.column_stack([w1, w2]), a)
    print("paper law, misspecified Q GLM (1, A, W1, W2):", np.round(bq, 4))
    print("paper law, misspecified g GLM (1, W1, W2):   ", np.round(bg, 4))
    print("  -> W coefficients ~ 0: both limits are W-free, so Q0 - Qbar and g0 - gbar are")
    print("     functions of the shared index -W1 + 2 W1 W2: H1 holds in both branches.")


def qr0_grid(beta: np.ndarray, arm: float, grid: np.ndarray) -> np.ndarray:
    a = s.A_G / np.linalg.norm(s.A_G)
    b = np.array([-a[1], a[0]])
    x, wt = s._gh(160)
    W1 = grid[:, None] * a[0] + x[None, :] * b[0]
    W2 = grid[:, None] * a[1] + x[None, :] * b[1]
    r = s.q0(arm, W1, W2) - expit(beta[0] + beta[1] * arm + beta[2] * W1)
    return (r * wt[None, :]).sum(axis=1)


def law_l(n: int = 4_000_000) -> None:
    lim = np.load("_drdr_limits.npz")
    bq = lim["q_wrong"]
    tr = s.truth()
    w1 = rng.standard_normal(n)
    w2 = rng.standard_normal(n)
    g = s.g0(w1, w2)
    a = rng.binomial(1, g).astype(float)
    y = rng.binomial(1, s.q0(a, w1, w2)).astype(float)
    u = (s.A_G[0] * w1 + s.A_G[1] * w2) / np.linalg.norm(s.A_G)
    grid = np.linspace(u.min() - 1e-9, u.max() + 1e-9, 4001)
    D = {}
    F = {}
    for arm, pi, ind in ((1.0, g, a), (0.0, 1 - g, 1 - a)):
        qbar = expit(bq[0] + bq[1] * arm + bq[2] * w1)
        qr = np.interp(u, grid, qr0_grid(bq, arm, grid))
        name = "ey[1]" if arm == 1.0 else "ey[0]"
        D[name] = ind / pi * (y - qbar) + qbar - tr[name] - qr / pi * (ind - pi)
        F[name] = s.q0(arm, w1, w2) - qbar - qr
    D["ate"] = D["ey[1]"] - D["ey[0]"]
    X = np.column_stack([np.ones(n), w1, w2])
    S = X * (a - g)[:, None]
    l2 = float(np.sqrt(np.mean(F["ey[1]"] ** 2)))
    print(f"\nlaw L: L2 norm of (Q0 - Qbar - Qr0) at arm 1 = {l2:.4f} (0 would be H1)")
    sd_true = {}
    for name in ("ey[1]", "ey[0]", "ate"):
        coef = np.linalg.lstsq(S, D[name], rcond=None)[0]
        res = D[name] - S @ coef
        sd_true[name] = float(res.std())
        print(f"  {name:6s} sd(Theorem 1 curve) = {D[name].std():.4f}   sd(projected) = {res.std():.4f}"
              f"   predicted SE ratio (reported/true) = {D[name].std() / res.std():.4f}")
    # item 3: bias of the slow learner
    print("\nlaw L, g_n = expit(logit g0 + n^(-1/3) W2): predicted first-order bias")
    for nn in (1000, 4000, 16000, 64000):
        delta = nn ** (-1 / 3)
        gn = expit(logit(g) + delta * w2)
        r1 = float(np.mean(F["ey[1]"] * (g - gn) / g))
        r0 = float(np.mean(F["ey[0]"] * ((1 - g) - (1 - gn)) / (1 - g)))
        out = {"ey[1]": r1, "ey[0]": r0, "ate": r1 - r0}
        print(f"  n={nn:6d} " + "  ".join(
            f"{k}: R3={v:+.5f} bias/SD={v * np.sqrt(nn) / sd_true[k]:+.3f}" for k, v in out.items()))


if __name__ == "__main__":
    paper_law_check()
    law_l()
