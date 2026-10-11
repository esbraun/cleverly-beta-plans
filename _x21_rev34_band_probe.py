"""Rev3.4 planning probe (not evidence; copy of _x21_rev33_band_probe.py at R = 1,800-2,200, 600 sims):
the shipped calibration rule (99% bootstrap-percentile interval of the SE ratio inside
[0.93, 1.07], 99% interval of coverage inside [0.92, 0.98]), at R = 1,800, 2,000 and 2,200.

Estimates are N(0, 1) with a reported SE of 1 times a small replicate-level jitter (CV 3%).
The coverage interval uses Clopper-Pearson, which is the shipped binomial interval's family.
"""

import numpy as np
from scipy.stats import beta

rng = np.random.default_rng(7)
for R in (1800, 2000, 2200):
    passed_se = passed_cov = passed_both = 0
    sims = 600
    for _ in range(sims):
        est = rng.standard_normal(R)
        se = 1.0 + 0.03 * rng.standard_normal(R)
        idx = rng.integers(0, R, size=(1000, R))
        ratio = se[idx].mean(axis=1) / est[idx].std(axis=1, ddof=1)
        lo, hi = np.percentile(ratio, [0.5, 99.5])
        ok_se = lo >= 0.93 and hi <= 1.07
        k = int(np.sum(np.abs(est) <= 1.959964 * se))
        clo = beta.ppf(0.005, k, R - k + 1) if k > 0 else 0.0
        chi = beta.ppf(0.995, k + 1, R - k) if k < R else 1.0
        ok_cov = clo >= 0.92 and chi <= 0.98
        passed_se += ok_se
        passed_cov += ok_cov
        passed_both += ok_se and ok_cov
    print(f"R={R}: P(SE band) {passed_se / sims:.2f}, P(coverage band) {passed_cov / sims:.2f}, "
          f"P(both) {passed_both / sims:.2f}")
