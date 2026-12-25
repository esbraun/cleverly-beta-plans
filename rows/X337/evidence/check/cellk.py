"""A law for the contrast cell: which sizes let the residual limit pass a +-.15 SD bias gate and make the plan's rule fail it."""
import numpy as np
from rules import *
R = ("now", "plan", "residual", "residstart", "tiny")
for g1, n, d, reps in ((.3, 100000, 2e-4, 150), (.3, 100000, 1e-4, 150)):
    Z = []
    for s in range(reps):
        q = np.random.default_rng(s); w = (q.random(n) < .5) * 1.; a = (q.random(n) < g1 + (1 - 2 * g1) * w) * 1.; p = np.where(w > 0, 1 - d, d); y = (q.random(n) < p) * 1.
        Z.append([fit(y, a, np.c_[p, p], np.full(n, .5), "resid" if k == "residual" else k) for k in R])
    Z = np.array(Z); print(f"true propensity {g1}/{1-g1}, d={d:g}, n={n}, {reps} draws, ate bias/SD and bias/SE:", {k: (round(Z[:, i, 4].mean() / Z[:, i, 4].std(), 2), round(Z[:, i, 4].mean() / Z[:, i, 5].mean(), 2)) for i, k in enumerate(R)}, flush=True)
