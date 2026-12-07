"""Recurrent discrete visits with a two-point frailty. Oracle = observed-data intensity (frailty posterior).
Compare Wald on unit sums vs gaps pooled as rows."""
import numpy as np
from scipy import stats
from cleverly.survival import _pit
Z = np.array([0.3, 3.0]); P = np.array([0.5, 0.5]); MU = 0.08; S = 40; STOP = 0.02
def wald(z):
    n = z.shape[0]; d = z.mean(0); sig = z.T @ z / n
    v, V = np.linalg.eigh(sig); keep = v > 1e-10 * v.max()
    p = V[:, keep].T @ d; W = n * np.sum(p**2 / v[keep]); return stats.chi2.sf(W, keep.sum())
def one(n, rng, oracle):
    lo, hi, unit = [], [], []
    for i in range(n):
        zi = rng.choice(Z, p=P); post = P.copy(); M_before = 1.0
        for s in range(S):
            if rng.random() < STOP:  # stop decided independently
                lo.append(0.0); hi.append(M_before); unit.append(i); break
            lam = float(post @ (1 - np.exp(-Z * MU))) if oracle == "marginal" else 1 - np.exp(-zi * MU)
            if rng.random() < 1 - np.exp(-zi * MU):
                lo.append(M_before * (1 - lam)); hi.append(M_before); unit.append(i)
                M_before = 1.0
                post = post * (1 - np.exp(-Z * MU)); post /= post.sum()
            else:
                M_before *= (1 - lam)
                post = post * np.exp(-Z * MU); post /= post.sum()
        else:
            lo.append(0.0); hi.append(M_before); unit.append(i)
    c = _pit.interval_bins(np.array(lo), np.array(hi), 10)[:, :-1] - 0.1
    unit = np.array(unit)
    sums = np.zeros((n, 9)); np.add.at(sums, unit, c)
    return wald(c) < .05, wald(sums) < .05, len(lo) / n
for oracle in ("marginal", "conditional"):
    rng = np.random.default_rng(5)
    r = np.array([one(1000, rng, oracle) for _ in range(300)])
    print(oracle, "pooled rows rej", r[:, 0].mean(), "unit sums rej", r[:, 1].mean(), "gaps/unit", r[:, 2].mean())
