"""N2 audit probe for X21 rev3.4 (not evidence): law M arm keys under a fitted multinomial GLM.

Law M is `tests/studies/multi_arm_common.law()` (origin/main): W ~ N(0, I_3),
arm logits (0, 0.25 w0 - 0.15 w1, -0.15 w0 + 0.25 w1), and
Q(a, W) = expit(-0.5 + 0.6 code(a) + 0.6 w0 - 0.3 w1 + 0.2 w2), with code(a) = a here.

For each arm key a, it compares the SD of the Theorem 1 curve
    IC_Th1 = I_a Y/g_a - psi_a - (Qr_a/g_a)(I_a - g_a),  Qr_a = E(Y | A = a, g_a(W)),
with the SD of the first-order influence curve of the targeted IPTW when g is the unpenalized
multinomial MLE on X = (1, w0, w1, w2) (the planned `correct` learner):
    IC = IC_Th1 - c' I^-1 S,  c = E[(Q_a - Qr_a) (d g_a / d beta) / g_a],
S the multinomial score and I its information. Qr_a is computed by fine quantile binning of
g_a on a large Monte Carlo sample (2,000 bins). The same comparison on law P (Q = Qr) is a
sanity check and must give 1.000.
"""

from __future__ import annotations

import numpy as np
from scipy.special import expit, softmax

rng = np.random.default_rng(20261007)
N = 2_000_000
BINS = 2_000


def binned_mean(v, y, w):
    edges = np.quantile(v, np.linspace(0, 1, BINS + 1))
    idx = np.clip(np.searchsorted(edges, v, side="right") - 1, 0, BINS - 1)
    num = np.bincount(idx, weights=w * y, minlength=BINS)
    den = np.bincount(idx, weights=w, minlength=BINS)
    return (num / den)[idx]


def audit(name, X, G, Q):
    """X: (N, p) design of the fitted GLM; G: (N, K) true g; Q: (N, K) outcome means."""
    n, p = X.shape
    K = G.shape[1]
    # multinomial score for non-reference arms 1..K-1: S = (e_A - g)_j x X
    # information I = E[ (diag(g) - g g')_{jk} X X' ]
    m = K - 1
    info = np.zeros((m * p, m * p))
    for j in range(1, K):
        for k in range(1, K):
            wjk = G[:, j] * ((j == k) - G[:, k])
            info[(j - 1) * p : j * p, (k - 1) * p : k * p] = (X * wjk[:, None]).T @ X / n
    info_inv = np.linalg.inv(info)
    out = []
    for a in range(K):
        g = G[:, a]
        q = Q[:, a]
        qr = binned_mean(g, q, g)  # E(Q_a | A = a, g_a) = E(g_a Q_a | g_a)/E(g_a | g_a)
        psi = float(np.mean(q))
        # E over A and Y of IC_Th1^2 and of the cross term with the score, given W
        # IC_Th1 = I (Y - qr)/g + qr - psi ;  S_j = (I_j - g_j) X  (I_j = 1{A = j})
        var_th1 = np.mean((q * (1 - q) + (q - qr) ** 2) / g + 2 * (q - qr) * (qr - psi) + (qr - psi) ** 2)
        # d g_a / d beta_j = g_a (1{a = j} - g_j) X
        c = np.zeros(m * p)
        cov_ic_s = np.zeros(m * p)
        for j in range(1, K):
            dg = (g * ((a == j) - G[:, j]))[:, None] * X
            c[(j - 1) * p : j * p] = ((q - qr) / g)[:, None].T @ dg / n
            # E[IC_Th1 S_j | W] = E[(I_a (Y-qr)/g + qr - psi)(I_j - g_j)] X
            #   = [(q - qr)(1{a=j} - g_j)] X   (the qr - psi part has E[I_j - g_j | W] = 0)
            cov_ic_s[(j - 1) * p : j * p] = ((q - qr) * ((a == j) - G[:, j]))[:, None].T @ X / n
        b = info_inv @ c
        var_true = var_th1 - 2 * b @ cov_ic_s + b @ info @ b
        out.append((a, np.sqrt(var_th1), np.sqrt(var_true)))
    print(f"{name}: " + ", ".join(f"arm {a}: Th1 SD {s1:.4f} / true SD {s2:.4f} = {s1 / s2:.3f}" for a, s1, s2 in out))


# law M
w = rng.standard_normal((N, 3))
logits = np.column_stack([np.zeros(N), 0.25 * w[:, 0] - 0.15 * w[:, 1], -0.15 * w[:, 0] + 0.25 * w[:, 1]])
G = softmax(logits, axis=1)
Q = np.column_stack([expit(-0.5 + 0.6 * a + 0.6 * w[:, 0] - 0.3 * w[:, 1] + 0.2 * w[:, 2]) for a in range(3)])
X = np.column_stack([np.ones(N), w])
audit("law M, multinomial on (1, w0, w1, w2)", X, G, Q)
X2 = np.column_stack([np.ones(N), w[:, :2]])
audit("law M, multinomial on (1, w0, w1)", X2, G, Q)

# law P sanity (binary): W1 ~ U(-2, 2), W2 ~ Bern(0.5), logit g1 = -W1 + 2 W1 W2, Q = Qr
w1 = rng.uniform(-2, 2, N)
w2 = rng.integers(0, 2, N).astype(float)
lg = -w1 + 2 * w1 * w2
g1 = expit(lg)
G = np.column_stack([1 - g1, g1])
Q = np.column_stack([g1, expit(0.2 + lg)])
X = np.column_stack([np.ones(N), w1, w2, w1 * w2])
audit("law P (sanity), logistic on (1, W1, W2, W1 W2)", X, G, Q)
