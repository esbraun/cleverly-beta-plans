"""Choose a mirror witness (verifier probe): size of the g-branch linear term for several
misspecified g GLMs and slow-offset directions, on law L. Prints sqrt(n)*|T_ate|/SD-ish slope."""
import numpy as np
from scipy.special import expit
import _drdr_sim as s

rng = np.random.default_rng(3)
N = 2_000_000
w1 = rng.standard_normal(N); w2 = rng.standard_normal(N)
a = rng.binomial(1, s.g0(w1, w2)).astype(float)
x, wt = s._gh(160)
bq = np.array([-1.0, 2.0]) / np.sqrt(5.0); bp = np.array([bq[1], -bq[0]])
U, V = np.meshgrid(x, x, indexing="ij"); M = np.outer(wt, wt)
W1 = U * bq[0] + V * bp[0]; W2 = U * bq[1] + V * bp[1]
g0 = s.g0(W1, W2)
designs = {"W1": (w1, W1), "W2": (w2, W2)}
for gname, (col, COL) in designs.items():
    b = s._logistic(col[:, None], a)
    gb = expit(b[0] + b[1] * COL)
    for oname, off in (("W1", W1), ("W2", W2), ("perp", (2 * W1 + W2) / np.sqrt(5))):
        slope = 0.0
        for arm, pi0, pib in ((1.0, g0, gb), (0.0, 1 - g0, 1 - gb)):
            r = (pi0 - pib) / pib
            rbar = (r * wt[None, :]).sum(1, keepdims=True)
            pbar = (pi0 * wt[None, :]).sum(1, keepdims=True)
            h = r - pi0 * rbar / pbar
            q = s.q0(arm, W1, W2)
            t = float((M * h * q * (1 - q) * off).sum())
            slope += t if arm == 1.0 else -t
        print(f"g wrong on {gname} (beta={np.round(b,3)}), offset {oname}: ate slope {slope:+.4f};"
              f" sqrt(n) n^-1/3 slope at 1k/4k/16k = " + "/".join(f"{abs(slope)*n**(1/6):.3f}" for n in (1000,4000,16000)))
