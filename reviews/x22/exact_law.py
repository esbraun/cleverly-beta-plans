"""Exact-law check of the X22 (h) witness, by hand (no cleverly)."""

import numpy as np
from scipy.optimize import brentq
from scipy.special import expit, logit

# cells (W1, Z, A) with weight
cells = []
for w1 in (0, 1):
    for z in (0, 1):
        g0 = 0.25 + 0.25 * w1 + 0.25 * z
        for a in (0, 1):
            p = 0.25 * (g0 if a else 1 - g0)
            cells.append((w1, z, a, p, g0))
W1, Z, A, P, G0 = (np.array(c, float) for c in zip(*cells))
gbar = 0.375 + 0.25 * W1
Q0 = lambda a, w1: 0.2 + 0.3 * a + 0.2 * w1


def run(k, g, lo=0.0, hi=1.0, delta=0.1):
    Y = Q0(A, W1)
    Q1 = Q0(1, W1) + delta * k  # fitted arm-1 prediction
    psi0 = np.sum(P * Q0(1, W1))
    H = A / g
    # linear
    eps = np.sum(P * H * (Y - Q1)) / np.sum(P * H * H)
    lin = np.sum(P * (Q1 + eps / g)) - psi0
    # logistic on scaled outcome
    ys = (Y - lo) / (hi - lo)
    qs = (Q1 - lo) / (hi - lo)

    def score(e):
        return np.sum(P * H * (ys - expit(logit(qs) + e / g)))

    e = brentq(score, -50, 50, xtol=1e-14)
    qstar = lo + (hi - lo) * expit(logit(qs) + e / g)
    log = np.sum(P * qstar) - psi0
    dform = np.sum(P * (1 - G0 / g) * delta * k)
    qform = np.sum(P * (1 - G0 / g) * (qstar - Q0(1, W1)))
    return lin, log, dform, qform


for name, k, g in [("k=Z", Z, gbar), ("k=W1", W1, gbar), ("g=g0", Z, G0)]:
    print(name, "Y in [0,1]:", ["%.7f" % v for v in run(k, g)])
    print(name, "Y scaled [0.2,0.7]+:", ["%.7f" % v for v in run(k, g, 0.2 - 1e-9, 0.8 + 1e-9)])
