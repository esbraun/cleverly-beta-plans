"""Rows an undeclared atom needs for rule (A) to flag it: smallest c with P(Poisson(lam) >= c) < 1e-6/k."""
import numpy as np
from scipy.stats import poisson, truncnorm
f_mode = truncnorm.pdf(6.0, -2, 2, loc=6, scale=1.5)
for n in (2_000, 10_000, 100_000, 1_000_000):
    for label, lam, k in (("unrounded", 1.0, n), ("cent-rounded, at the mode", n * 0.01 * f_mode, 600)):
        c = 5
        while poisson.sf(c - 1, lam) >= 1e-6 / k:
            c += 1
        extra = c - lam if label != "unrounded" else c
        print(f"n={n:>9,} {label:26s} lam={lam:8.1f} c*={c:6d} atom rows needed ~{extra:7.1f} = share {extra / n:.5f} (x sqrt(n): {extra / np.sqrt(n):.2f})")
