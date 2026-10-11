"""Verifier spot check (not evidence): the reviewers' law-PD `always` arm SE ratio (1.060, probe Part C).

Independent code. Law PD: W1 ~ U(-2, 2), W2 ~ Bern(1/2), logit g1 = -W1 + 2 W1 W2,
Q(1, W) = expit(logit g1 + 0.2 + W1). The g0 level set {g1 = expit(t)} is the pair
{(W1 = -t, W2 = 0), (W1 = t, W2 = 1)}, each with density 1/8 on t in (-2, 2), so
Qr0(t) = E[Q | g0] is the average of Q over the pair weighted by the density (equal weights).
The GLM is logistic on X = (1, W1, W2, W1 W2). The true curve is IC_Th1 - c' I^-1 X (A - g1),
c = E[(Q - Qr)(1 - g) X], I = E[g (1 - g) X X'] (derivation in X21-validity-verification.md).
"""

import numpy as np
from scipy.special import expit

x, w = np.polynomial.legendre.leggauss(4000)
t = 2.0 * x                       # t in (-2, 2)
wt = w * 2.0 / 4.0                # density of W1 is 1/4
out = {}
for w2 in (0.0, 1.0):
    w1 = -t if w2 == 0 else t     # both points of the level set g1 = expit(t)
    g = expit(t)
    q = expit(t + 0.2 + w1)
    out[w2] = (w1, g, q)
qr = 0.5 * (out[0.0][2] + out[1.0][2])
psi = sum(0.5 * np.sum(wt * out[w2][2]) for w2 in (0.0, 1.0))
var_th1 = 0.0
c = np.zeros(4)
info = np.zeros((4, 4))
for w2 in (0.0, 1.0):
    w1, g, q = out[w2]
    m = 0.5 * wt
    var_th1 += np.sum(m * ((q * (1 - q) + (q - qr) ** 2) / g + 2 * (q - qr) * (qr - psi) + (qr - psi) ** 2))
    X = np.column_stack([np.ones_like(t), w1, np.full_like(t, w2), w1 * w2])
    c += (m * (q - qr) * (1 - g)) @ X
    info += (X * (m * g * (1 - g))[:, None]).T @ X
var_true = var_th1 - c @ np.linalg.solve(info, c)
print(f"PD always: psi0 {psi:.6f}, SD Th1 {np.sqrt(var_th1):.4f}, SD true {np.sqrt(var_true):.4f}, "
      f"ratio {np.sqrt(var_th1 / var_true):.4f} (reviewers: 0.8033 / 0.7579 = 1.060)")
