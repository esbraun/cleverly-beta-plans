"""Plan rev 8, 4.2 M20 and 5.3 `submodel_witness`: law S, n = 2000, oracle h and r, S iie, the
shipped weighted submodel and the pooled (unweighted) submodel as a mutation arm on the same draws.
Coverage rule of 5.1: the 99% interval of the coverage, c +/- 2.5758 sqrt(c(1 - c)/R), inside
(0.92, 0.98).  The shipped arm must pass and the mutation arm must fail.  Readings from remedy.md
(2,000 fresh draws, `remedy_S.txt`): weighted 0.948 (MC SE 0.005), pooled 0.910 (0.006).  The
pass probability is taken predictively over N(reading, MC SE^2) and printed at R = 2,000 and 4,000.
Usage: witness8.py"""
import numpy as np
from scipy.stats import norm
x, wq = np.polynomial.hermite_e.hermegauss(20); wq = wq / wq.sum()


def p_pass(c, R):
    # P(lower > 0.92 and upper < 0.98) for the estimate chat ~ N(c, c(1-c)/R), lower = chat - z s
    s = np.sqrt(c * (1 - c) / R); z = 2.5758
    return norm.cdf((0.98 - z * s - c) / s) - norm.cdf((0.92 + z * s - c) / s)


for R in (2000, 4000):
    ship = np.sum(wq * p_pass(0.948 + 0.005 * x, R))
    mut = 1 - np.sum(wq * p_pass(0.910 + 0.006 * x, R))
    print(f"R = {R}: shipped arm passes {ship:.4f}; mutation arm fails {mut:.4f}; both {ship * mut:.4f}")
