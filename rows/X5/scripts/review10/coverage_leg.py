"""Review 10: the coverage leg that plan rev 8.2's IPSI R rule (5.4) leaves out. One row's chance
that its exact 99% Clopper-Pearson coverage interval lies inside (0.92, 0.98), by true coverage p
and R, and a 22-row family with k rows at p = 0.936 (the static gated S iie reading) and the rest at
0.95. Usage: coverage_leg.py"""
import numpy as np
from scipy.stats import beta, binom


def cp(k, n, a=0.01):
    lo = np.where(k > 0, beta.ppf(a / 2, k, n - k + 1), 0.0)
    hi = np.where(k < n, beta.ppf(1 - a / 2, k + 1, n - k), 1.0)
    return lo, hi


def cov_pass(p, R):
    k = np.arange(R + 1)
    lo, hi = cp(k, R)
    ok = (lo > 0.92) & (hi < 0.98)
    return float(binom.pmf(k[ok], R, p).sum())


for R in (4000, 4400, 5600, 8000):
    one = {p: cov_pass(p, R) for p in (0.95, 0.94, 0.936, 0.93)}
    fam = {k: one[0.936] ** k * one[0.95] ** (22 - k) for k in (2, 4, 6)}
    print(f"R = {R:5,}: one row " + ", ".join(f"p {p}: {v:.3f}" for p, v in one.items())
          + " | 22 rows, k at 0.936: " + ", ".join(f"k={k} {v:.3f}" for k, v in fam.items()))
