"""X82 part J plan check j1: band-rank placebo versus a restricted (within-band) permutation.

Law: W ~ U(0, 1); band [L, U] = [2W, 2W + h]; A = L + h * V, V ~ Beta(2, 2) independent of W;
Y = 1.0 * A + sin(6 W) + N(0, 1).  The true dose slope is 1.  Estimator: OLS of Y on
(1, A*, W, W^2), a misspecified W part.  Statistic: the A* coefficient, whose placebo null is 0.

band-rank: u = (A - L) / (U - L) permuted uniformly, A* = L + u (U - L).
restricted: a uniform swap chain over permutations that keep every dose inside its row's band
(10 swap proposals per unit, started from the observed assignment), an approximate sampler.
plain: the unrestricted permutation (leaves the band; shown for the out-of-band share only).
"""
import numpy as np

def fit_slope(y, a, w):
    x = np.column_stack([np.ones_like(w), a, w, w**2])
    return np.linalg.lstsq(x, y, rcond=None)[0][1]

def restricted(a, lo, hi, rng, sweeps=10):
    a = a.copy(); n = a.size
    for _ in range(sweeps * n):
        i, j = rng.integers(n, size=2)
        if lo[i] <= a[j] <= hi[i] and lo[j] <= a[i] <= hi[j]:
            a[i], a[j] = a[j], a[i]
    return a

rng = np.random.default_rng(20261022)
n, R, D = 400, 10, 100
for h in (2.0, 0.5, 0.1):
    rank, restr, outside = [], [], []
    for d in range(D):
        w = rng.uniform(size=n); lo = 2 * w; hi = lo + h
        a = lo + h * rng.beta(2, 2, size=n)
        y = a + np.sin(6 * w) + rng.normal(size=n)
        u = (a - lo) / (hi - lo)
        rank.append(np.mean([fit_slope(y, lo + rng.permutation(u) * (hi - lo), w) for _ in range(R)]))
        restr.append(np.mean([fit_slope(y, restricted(a, lo, hi, rng), w) for _ in range(R)]))
        p = rng.permutation(a); outside.append(np.mean((p < lo) | (p > hi)))
    print(f"h={h:4.1f}: band-rank mean slope {np.mean(rank):+.3f} (MC SE {np.std(rank)/np.sqrt(D):.3f}); "
          f"restricted {np.mean(restr):+.3f} (MC SE {np.std(restr)/np.sqrt(D):.3f}); "
          f"plain permutation out-of-band share {np.mean(outside):.3f}")
