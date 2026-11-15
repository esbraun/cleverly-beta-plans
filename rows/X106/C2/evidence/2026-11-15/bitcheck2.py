import numpy as np
from cleverly.survival.cox import CoxHazard
from cleverly.survival.engine import _jumps
from cleverly.survival._targeting import point_weights
rng = np.random.default_rng(0)
n, p = 5000, 5
X = rng.normal(size=(n, p)); t = rng.exponential(size=n); e = rng.binomial(1, .6, n).astype(float)
m = CoxHazard("interaction").fit(X, t, e)
grid = np.unique(t)
full = _jumps(m.cumulative_hazard(X, grid))
scale = np.exp(m.linear_predictor(X))
cum = np.concatenate([[0.0], np.cumsum(m.baseline_jumps_)])
base = cum[np.searchsorted(m.baseline_times_, grid, side="right")]
ok = all(np.array_equal(_jumps(scale[s:s+c, None] * base[None, :]), full[s:s+c]) for c in (1, 3, 64, 1000) for s in range(0, n, c))
print("cached-scale chunk regeneration bitwise:", ok)
A = rng.normal(size=(n, grid.size)); W = point_weights(np.array([10, 500, grid.size - 1]), grid.size).T
F = A @ W
ok = all(np.array_equal(A[s:s+c] @ W, F[s:s+c]) for c in (1, 2, 3, 5, 17) for s in range(0, n, c))
print("point-row gemm chunk-invariant:", ok, np.array_equal(F, A[:, [10, 500, grid.size - 1]]))
