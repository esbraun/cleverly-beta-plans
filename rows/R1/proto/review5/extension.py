"""Plan review 5: chance that the riesz-point n = 1,000 pilot extension (1,200 more draws) leaves
the (ey1, n = 1,000) paired cell short of 0.95 at the budget ceiling (79 CPU-h / 19 s = ~15,000).

The new block is the pilot's paired rows resampled, shifted by a draw of the pilot-mean
uncertainty (the true mean read as normal about the pilot mean).
"""
import numpy as np
import pandas as pd

from tests.studies import riesz_point as study, riesz_point_pilot as pilot
from tests.studies import riesz_sizing as S

t = pd.read_csv(pilot.DRAWS_CSV)
k = ("ey1", 1000)
d = t[(t.n == 1000) & (t.arm == "D-Qwrong") & (t.estimand == "ey1")].sort_values("replicate").raw_error.to_numpy()
c = t[(t.n == 1000) & (t.arm == "C-additive") & (t.estimand == "ey1")].sort_values("replicate").raw_error.to_numpy()
cov = np.cov(np.vstack([d, c]))
rng = np.random.default_rng(5)
S.SIMULATIONS = 4000
for R in (12000, 15200):
    fails = []
    for _ in range(300):
        shift = rng.multivariate_normal([0, 0], cov / len(d))
        idx = rng.integers(0, len(d), len(d))
        d2 = np.concatenate([d, d[idx] - d.mean() + d.mean() + shift[0]])
        c2 = np.concatenate([c, c[idx] + shift[1]])
        p = S.paired_separation({k: d2}, {k: c2}, {k: study.ADDITIVE_LIMITS["ey1"]}, R, seed=int(rng.integers(1e9)))
        fails.append(p["gate"] < 0.95)
    print(f"R={R}: P(extended pilot sizes the cell below 0.95) = {np.mean(fails):.3f}")
