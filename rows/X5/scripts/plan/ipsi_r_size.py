"""Plan rev 8.2 (review 9 minor 5): the IPSI calibration family's R in its own terms.

The 22-row SE leg of 5.1's band rule (99% interval of the SE ratio inside (0.93, 1.07), SD
sqrt(c / R)), with each row's true SE ratio drawn iid N(1, tau^2) (a between-row spread), at
c = 0.572 and at c = 1.0: the family pass by R, the at-target R (the smallest multiple of 400 with
pass >= 0.95), and the smallest such R at each spread. No static reading enters.
Usage: ipsi_r_size.py"""
import numpy as np
from scipy.stats import norm

Z99 = norm.ppf(0.995)
X, W = np.polynomial.hermite_e.hermegauss(80)
W = W / W.sum()


def row_pass(r, R, c):
    s = np.sqrt(c / R)
    return norm.cdf((1.07 - r) / s - Z99) - norm.cdf((0.93 - r) / s + Z99)


def family(R, c, tau, rows=22):
    return float(np.sum(W * row_pass(1 + tau * X, R, c))) ** rows


for c in (0.572, 1.0):
    print(f"c = {c}:")
    for R in (4000, 6000, 8000, 12000):
        print(f"  R = {R:6,}: " + ", ".join(f"tau {t:.3f} {family(R, c, t):.3f}"
                                           for t in (0.0, 0.005, 0.01, 0.015)))
    for t in (0.0, 0.005, 0.01, 0.015):
        R = next((R for R in range(400, 40001, 400) if family(R, c, t) >= 0.95), None)
        print(f"  smallest R with pass >= 0.95 at tau {t:.3f}: {R}")
