"""Mirror-branch prediction (verifier probe): Q correct + slow offset, g misspecified GLM on W1.

First-order term of the g-misspecification branch (Benkeser et al. 2017, Appendix B, R5~):
    T_a = P0[(Q0_a - Qn_a) * h_a],  h_a = r_a - pi0_a * E[r_a | Q0_a] / E[pi0_a | Q0_a],
    r_a = (pi0_a - pibar_a) / pibar_a,
with Qn_a = expit(logit Q0_a + delta W1) (the slow offset of _drdr_sim.py), delta = n^(-1/3).
Conditional expectations given Q0_a(W) = function of u_q = (-W1 + 2 W2)/sqrt(5) by Gauss-Hermite.
"""
import numpy as np
from scipy.special import expit
import _drdr_sim as s

lim = np.load("_drdr_limits.npz"); bg = lim["g_wrong"]
x, wt = s._gh(160)
bq = np.array([-1.0, 2.0]) / np.sqrt(5.0); bp = np.array([bq[1], -bq[0]])
U, V = np.meshgrid(x, x, indexing="ij"); M = np.outer(wt, wt)
W1 = U * bq[0] + V * bp[0]; W2 = U * bq[1] + V * bp[1]
g0 = s.g0(W1, W2); gb = expit(bg[0] + bg[1] * W1)
sd_ate = 0.0
out = {}
for arm, pi0, pib in ((1.0, g0, gb), (0.0, 1 - g0, 1 - gb)):
    r = (pi0 - pib) / pib
    rbar = (r * wt[None, :]).sum(1, keepdims=True)          # E[r | u_q]
    pbar = (pi0 * wt[None, :]).sum(1, keepdims=True)        # E[pi0 | u_q]
    h = r - pi0 * rbar / pbar
    q = s.q0(arm, W1, W2)
    out[arm] = float((M * h * q * (1 - q) * W1).sum())     # dT/d(delta), up to sign
    print(f"arm {arm}: E[h Q(1-Q) W1] = {out[arm]:+.5f};  L2(h) = {np.sqrt((M*h**2).sum()):.4f}")
print("ate slope:", out[1.0] - out[0.0])
for n in (1000, 4000, 16000):
    d = n ** (-1/3)
    print(n, "predicted |ate term| x sqrt(n) =", abs(out[1.0] - out[0.0]) * d * np.sqrt(n))
