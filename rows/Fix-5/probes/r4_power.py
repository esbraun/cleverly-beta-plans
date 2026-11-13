"""Rev 4 planner pass probabilities: floors, the Wald control, and the SE-ratio clauses (normal theory)."""

import numpy as np
from scipy.stats import beta, binom, norm

rng = np.random.default_rng(2)


def cpl(k, n):
    return beta.ppf(0.005, k, n - k + 1)


def cpu(k, n):
    return beta.ppf(0.995, k + 1, n - k)


def floor_k(n):
    k = int(0.85 * n)
    while cpl(k, n) < 0.90:
        k += 1
    return k


def control_k(n):
    k = n - 1
    while cpu(k, n) >= 0.95:
        k -= 1
    return k


def clause(rho, R, lo=0.93, hi=None, f=0.5):
    """P(non-red) for an SE ratio rho: s = rho sqrt(f / R), f = 1/2 for near-normal errors."""
    s = rho * np.sqrt(f / R)
    p = norm.cdf((rho - lo - 2.576 * s) / s)
    if hi is not None:
        p -= norm.sf((hi + 2.576 * s - rho) / s)
    return p


for n in (1000, 1600, 2600, 3600):
    print("floor", n, floor_k(n), "control", control_k(n))
print("Wald control, Jeffreys over the 1,000 committed tau5 draws")
for cov in (0.916, 0.917, 0.919, 0.923):
    p = rng.beta(0.5 + cov * 1000, 0.5 + (1 - cov) * 1000, 400_000)
    print(cov, [(R, round(float(binom.cdf(control_k(R), R, p).mean()), 4)) for R in (1800, 2200, 2600)])
print("twin floor, point and Jeffreys over a 400-draw pilot")
for R in (1000, 1600):
    for c in (0.93, 0.94, 0.945, 0.95):
        p = rng.beta(0.5 + c * 400, 0.5 + (1 - c) * 400, 400_000)
        print(R, c, round(float(binom.sf(floor_k(R) - 1, R, c)), 4),
              round(float(binom.sf(floor_k(R) - 1, R, p).mean()), 4))
print("option clause, P(non-red)")
for rho in (0.975, 0.985, 1.0, 1.03):
    print(rho, [(R, round(float(clause(rho, R)), 4)) for R in (1000, 2600, 2800, 4400)])
print("Wald calibration band [0.93, 1.07]")
for rho in (0.975, 0.985, 0.99, 1.0):
    print(rho, [(R, round(float(clause(rho, R, hi=1.07)), 4)) for R in (2800, 3600, 4400)])
print("sdr_default_pseudo trigger", control_k(600), [round(float(binom.cdf(control_k(600), 600, c)), 3) for c in (0.904, 0.915)])
