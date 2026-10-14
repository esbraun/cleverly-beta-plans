"""X40 rev 2 calibration sizing: the pilot size per arm and the R it implies (arm-pooled rule).

Reuses the reviewer's model (reviews/x40/pass_prob.py): rho_j = m + e + u_j, e shared through the
pooled pilot mean, u_j ~ N(0, tau^2) with tau at its 80% upper bound from the chi-square of the
arm means; c = 1.0692 fitted to the recorded pass probability 0.95 at R = 2,400.
Median case: true tau = 0, observed pilot mean m.
"""
import sys
sys.path.insert(0, "/home/claude/cleverly-beta-plans/reviews/x40/rev2")
import numpy as np
from scipy.stats import chi2
import pass_prob_lib as pp
c = pp.c_fit
print(f"c = {c:.4f}")
for study, arms in (("S1", 7), ("S2", 16)):
    for P in (1000, 2000, 3000, 4000):
        sigma = c / np.sqrt(2.0 * P)
        factor = chi2.median(arms - 1) / chi2.ppf(0.2, arms - 1)
        tau_ub = sigma * np.sqrt(max(factor - 1.0, 0.0))
        for m in (1.0, 1.005, 1.01):
            R, pc, fw = pp.smallest_R(c, m, sigma**2 / arms, tau_ub, arms)
            print(f"{study} arms={arms} pilot={P}/arm m={m:.3f}: noise SD {sigma:.4f}, tau_UB80 {tau_ub:.4f} -> R={R} (per-cell {pc:.3f}, FW {fw:.3f})")
