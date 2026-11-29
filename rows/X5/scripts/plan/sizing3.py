"""Rev 3 sizing of the bias rules (tests/studies/repeated_sizing.py:198 and the equivalence
probability beside it), in own-SD units, at R = 1,000 and R = 2,000."""
import numpy as np
from scipy.stats import norm, binom
z, m = 2.5758, 0.25
pequ = lambda b, R: norm.cdf(np.sqrt(R) * (m - b) - z) - norm.cdf(-np.sqrt(R) * (m + b) + z)
pdisc = lambda g, R: norm.cdf(np.sqrt(R) * (abs(g) - m) - z)
for R in (1000, 2000):
    print(f"R={R}: P(equiv) " + " ".join(f"b={b}:{pequ(b, R):.5f}" for b in (0, 0.05, 0.08, 0.10, 0.123, 0.15, 0.20)))
    print(f"   P(disc) " + " ".join(f"g={g}:{pdisc(g, R):.4f}" for g in (0.30, 0.336, 0.35, 0.377, 0.40, 0.429, 0.45)))
    print(f"   threshold P>=0.999: {m + (z + norm.ppf(0.999)) / np.sqrt(R):.3f}, P>=0.90: {m + (z + norm.ppf(0.90)) / np.sqrt(R):.3f},"
          f" largest b with P(equiv)>=0.999: {m - (z + norm.ppf(0.999)) / np.sqrt(R):.3f}")
import sys
for k in map(int, sys.argv[1:]):
    print(f"family of {k} rows at R=2000: b=0.05 {pequ(0.05, 2000)**k:.4f}  b=0.10 {pequ(0.10, 2000)**k:.4f}")
# power: the 99% lower bound of the rejection rate must exceed 0.80 at R = 1,000
for p in (0.912, 0.996, 0.999):
    R = 1000; crit = next(c for c in range(R + 1) if c / R - z * np.sqrt(c / R * (1 - c / R) / R) > 0.80)
    print(f"power {p}: P(lower bound > 0.80 at R=1000) = {1 - binom.cdf(crit - 1, R, p):.6f}")
