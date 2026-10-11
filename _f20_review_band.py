"""F20 review probe: exact EIF covariance of (ey_obs, ey0, par, paf) on L1 and band-control power."""

import numpy as np
from scipy import stats

from tests import discrete_law_mar as m

p = np.asarray(m.PROBS, dtype=float).reshape(-1)
o = float(m.functional(m.PROBS, "ey_obs"))
z = float(m.functional(m.PROBS, "ey0"))
d_obs = np.asarray(m.eif("ey_obs"), dtype=float).reshape(-1)
d_0 = np.asarray(m.eif("ey0"), dtype=float).reshape(-1)
print("mean eif", p @ d_obs, p @ d_0)
d_par = d_obs - d_0
d_paf = -d_0 / o + z * d_obs / o**2
D = np.column_stack([d_obs, d_0, d_par, d_paf])
C = (D * p[:, None]).T @ D
sd = np.sqrt(np.diag(C))
R = C / np.outer(sd, sd)
print("sd", sd.round(5))
print("corr\n", R.round(4))
v_nocov_par = C[0, 0] + C[1, 1]
print("par SE ratio dropped cov", np.sqrt(v_nocov_par / C[2, 2]))
a, b = -1 / o, z / o**2
v_nocov_paf = a * a * C[1, 1] + b * b * C[0, 0]
print("paf SE ratio dropped cov", np.sqrt(v_nocov_paf / C[3, 3]))
print("eigvals of corr", np.linalg.eigvalsh(R).round(6))
rng = np.random.default_rng(1)
# Regularize the rank-deficient family for sampling.
L = np.linalg.cholesky(R + 1e-12 * np.eye(4))
Zs = rng.standard_normal((2_000_000, 4)) @ L.T
crit = stats.norm.ppf(0.975)
joint_pointwise = np.mean(np.all(np.abs(Zs) <= crit, axis=1))
print("pointwise-joint coverage of 4", joint_pointwise)
mx = np.max(np.abs(Zs), axis=1)
print("simultaneous crit", np.quantile(mx, 0.95))
for sub in ([0, 1], [0, 1, 2]):
    print(sub, "pointwise-joint", np.mean(np.all(np.abs(Zs[:, sub]) <= crit, axis=1)))
