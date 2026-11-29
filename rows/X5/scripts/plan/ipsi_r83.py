"""Plan rev 8.3 (review 10 major 1): the IPSI calibration R = max(8,000, the need at the rows' c).

For each R, the largest common row c at which the 22-row SE leg (5.1's band rule, true SE ratio
1) passes with at least 0.95, and the IPSI worst-case cost at that R (5.4: 387,700 n = 2000
equivalents at R = 8,000, plus 2 laws x (R - 8,000) gated fits, at 2.5 s a fit), against the
280 CPU-hour budget.
Usage: ipsi_r83.py"""
import numpy as np
from scipy.stats import norm

Z99 = norm.ppf(0.995)


def family(R, c, rows=22):
    s = np.sqrt(c / R)
    return (norm.cdf(0.07 / s - Z99) - norm.cdf(-0.07 / s + Z99)) ** rows


def cmax(R):
    cs = np.arange(0.40, 4.0, 0.001)
    ok = [c for c in cs if family(R, c) >= 0.95]
    return max(ok)


for R in (8000, 10000, 12000, 14000, 15600, 16000):
    worst = 387_700 + 2 * (R - 8000)
    print(f"R = {R:6,}: 22 rows covered up to c = {cmax(R):.2f}; worst case {worst:,} "
          f"equivalents = {worst * 2.5 / 3600:.1f} CPU-h")
Rb = max(R for R in range(8000, 40001, 400) if (387_700 + 2 * (R - 8000)) * 2.5 / 3600 <= 280)
print(f"largest R within 280 CPU-h: {Rb:,} (covers c up to {cmax(Rb):.2f})")
