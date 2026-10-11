"""Probe: chance that a perfectly calibrated cell passes the interval_calibration verdict.

Estimates ~ N(0, 1), reported SE = 1 * (1 + small noise), covered at the nominal 95% rate.
The SE-ratio interval is a 99% percentile bootstrap over replicates; coverage uses a 99%
Clopper-Pearson interval.  Bands: SE ratio (0.93, 1.07), coverage (0.92, 0.98).
"""

import numpy as np
from scipy import stats

rng = np.random.default_rng(1)


def passes(R: int, se_noise: float = 0.05, true_ratio: float = 1.0) -> tuple[bool, bool]:
    est = rng.normal(size=R)
    se = true_ratio * (1 + se_noise * rng.normal(size=R))
    idx = rng.integers(0, R, size=(1000, R))
    ratios = se[idx].mean(1) / est[idx].std(1, ddof=1)
    lo, hi = np.quantile(ratios, [0.005, 0.995])
    ratio_ok = lo > 0.93 and hi < 1.07
    covered = np.abs(est) <= 1.959964 * se
    k = covered.sum()
    clo = stats.beta.ppf(0.005, k, R - k + 1)
    chi = stats.beta.ppf(0.995, k + 1, R - k)
    return ratio_ok, (clo > 0.92 and chi < 0.98)


for R in (1000, 1200, 2400, 4000):
    for true_ratio in (1.0, 0.98):
        res = [passes(R, true_ratio=true_ratio) for _ in range(200)]
        r = np.mean([a for a, _ in res])
        both = np.mean([a and b for a, b in res])
        print(f"R={R} true_ratio={true_ratio}: P(se-ratio pass)={r:.2f}  P(cell pass)={both:.2f}")
