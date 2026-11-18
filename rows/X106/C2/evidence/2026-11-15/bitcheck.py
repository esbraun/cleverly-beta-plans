import numpy as np
from cleverly.survival.cox import CoxHazard
from cleverly.survival.engine import _jumps
rng = np.random.default_rng(0)
n, p = 5000, 5
X = rng.normal(size=(n, p)); t = rng.exponential(size=n); e = rng.binomial(1, .6, n).astype(float)
m = CoxHazard("interaction").fit(X, t, e)
grid = np.unique(t)
full = _jumps(m.cumulative_hazard(X, grid))
bad = 0
for c in (1, 2, 3, 7, 64, 333, 1000):
    for s in range(0, n, c):
        part = _jumps(m.cumulative_hazard(X[s:s+c], grid))
        if not np.array_equal(part, full[s:s+c]): bad += 1; break
print("cox subset predictions bitwise:", bad == 0)
ev = np.unique(t[e > 0])
nz = (full != 0).any(axis=0)
print("nonzero columns subset of event times:", set(grid[nz]) <= set(ev), nz.sum(), ev.size, grid.size)
# GEMM row invariance for restricted weights
M, Q = grid.size, 3
A = rng.normal(size=(n, M)); W = rng.random(size=(M, Q))
F = A @ W
bad = 0
for c in (1, 2, 3, 5, 17, 256, 1000):
    for s in range(0, n, c):
        if not np.array_equal(A[s:s+c] @ W, F[s:s+c]): bad += 1; print("gemm differs at c", c); break
print("gemm row-invariant:", bad == 0)
