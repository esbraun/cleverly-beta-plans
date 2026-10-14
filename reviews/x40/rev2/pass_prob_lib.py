"""Calibration-cell R under the arm-pooled predictive rule (X40 plan review).

Per cell, the 99% bootstrap SE-ratio interval must lie inside [0.93, 1.07].  Given the true
ratio rho and R replicates, the estimated ratio is ~ N(rho, sigma_R^2) and the interval is
rho_hat +/- 2.576 sigma_R, sigma_R = c / sqrt(2 R).  c is fitted to AGENT-BRIEF's recorded
pass probability 0.95 at R = 2,400 for a perfectly calibrated cell (c = 1.069); c = 1 is the
plan's optimistic approximation.

Predictive rule: rho_j = m + e + u_j, e ~ N(0, s^2 / k_eff) shared by the arms (pooled pilot
mean error), u_j ~ N(0, tau^2) per arm, tau at its 80% upper bound.  s^2 / k_eff is the
variance of a pooled pilot SE-ratio mean: c^2 / (2 * draws_per_arm * arms).
Family-wise pass = E_e[ prod_j P_j(e) ].
"""

import numpy as np
from scipy.stats import norm

Z = norm.ppf(0.995)
HALF = 0.07


def cell_pass(rho, R, c):
    sig = c / np.sqrt(2.0 * R)
    slack = HALF - Z * sig
    if slack <= 0:
        return np.zeros_like(rho)
    return norm.cdf((slack - (rho - 1.0)) / sig) - norm.cdf((-slack - (rho - 1.0)) / sig)


def calibrate_c():
    lo, hi = 0.9, 1.3
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if cell_pass(np.array([1.0]), 2400, mid)[0] > 0.95:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


GH_X, GH_W = np.polynomial.hermite_e.hermegauss(80)
GH_W = GH_W / GH_W.sum()


def probabilities(R, c, m, s2k, tau, cells):
    # inner: E_u[cell_pass(m + e + u)] for each e node; outer over e.
    per_e = []
    for e in np.sqrt(s2k) * GH_X:
        rho = m + e + tau * GH_X
        per_e.append(np.sum(GH_W * cell_pass(rho, R, c)))
    per_e = np.array(per_e)
    per_cell = float(np.sum(GH_W * per_e))
    fw = float(np.sum(GH_W * per_e**cells))
    return per_cell, fw


def smallest_R(c, m, s2k, tau, cells):
    for R in range(400, 40_001, 400):
        pc, fw = probabilities(R, c, m, s2k, tau, cells)
        if fw >= 0.95 and pc >= 0.90:
            return R, pc, fw
    return None, *probabilities(40_000, c, m, s2k, tau, cells)


c_fit = calibrate_c()
