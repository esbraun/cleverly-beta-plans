"""X46 rev 2 review: correlation of the two MSM coefficients on law M at 8,000 (median rows),
and the pointwise joint coverage after re-centring the duration term at m* = -cov(b0,b1)/var(b1).
"""
import sys
import numpy as np, pandas as pd
from scipy.stats import multivariate_normal, norm
sys.path.insert(0, "/home/claude/cleverly-tmle"); sys.path.insert(0, "/home/claude/cleverly-beta-plans/_x46/rem")
import pilot
d = pd.concat([pd.read_csv(f, float_precision="round_trip") for f in ("pilot3_g01_M_8000.csv.gz", "pilot3_g01b_M_8000.csv.gz")])
w = d.pivot(index="seed", columns="name", values="psi_med")
b0, b1 = w["msm_regimen[(intercept)]"].to_numpy(), w["msm_regimen[duration]"].to_numpy()
c = np.cov(b0, b1)
r = c[0, 1] / np.sqrt(c[0, 0] * c[1, 1])
print(f"samples {len(b0)} corr(b0,b1) {r:.3f}")
def joint_pointwise(rho):
    z = norm.ppf(0.975)
    return multivariate_normal(mean=[0, 0], cov=[[1, rho], [rho, 1]]).cdf([z, z], lower_limit=[-z, -z])
print(f"pointwise joint coverage at this corr (Gaussian) {joint_pointwise(r):.4f}")
m = -c[0, 1] / c[1, 1]
v0 = c[0, 0] + m * m * c[1, 1] + 2 * m * c[0, 1]
print(f"m* {m:.4f}; corr after centring {(c[0,1] + m*c[1,1]) / np.sqrt(v0 * c[1,1]):.3f}; pointwise joint {joint_pointwise(0.0):.4f}")
for rho in (0.3, 0.5, 0.7):
    print(f"pointwise joint at |corr| {rho}: {joint_pointwise(rho):.4f}")
