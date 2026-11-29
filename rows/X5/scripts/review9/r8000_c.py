"""Review 9: the largest row dispersion c at which R = 8,000 still gives the 27-row (and 22-row)
calibration family a pass of 0.95 at SE ratio 1 (SE leg, plan 5.1's row_pass model), and the
Bonferroni z over 22 rows."""
import numpy as np
from scipy.stats import norm

Z99 = norm.ppf(0.995)


def row_pass(r, R, c):
    s = np.sqrt(c / R)
    return norm.cdf((1.07 - r) / s - Z99) - norm.cdf((0.93 - r) / s + Z99)


for rows in (27, 22):
    cs = np.arange(0.5, 2.0, 0.01)
    ok = [c for c in cs if row_pass(1.0, 8000, c) ** rows >= 0.95]
    print(f"{rows} rows: family pass >= 0.95 at R = 8,000 for c up to {max(ok):.2f}; "
          f"pass at c = 0.572: {row_pass(1.0, 8000, 0.572) ** rows:.4f}")
print(f"bonferroni z over 22 rows: {norm.ppf(1 - 0.005 / 22):.4f}; over 27: {norm.ppf(1 - 0.005 / 27):.4f}")
