"""Review 8: the `submodel_witness` mutation arm read with the harness's directional control rule
(a calibration control passes only when its 99% Clopper-Pearson coverage interval lies wholly
below 0.92, `property_verdicts.COVERAGE_CONTROLS`; the SE-ratio controls likewise need the whole
interval outside the band), against witness8.py's non-directional rule (the interval not inside
(0.92, 0.98)). Mutation arm: pooled submodel, oracle h and r, S iie, 0.910 (MC SE 0.006) on the
remedy check's 2,000 fresh draws. Predictive over N(0.910, 0.006^2), exact binomial.
Usage: witness_directional.py"""
import numpy as np
from scipy.stats import beta, binom

x, wq = np.polynomial.hermite_e.hermegauss(40); wq = wq / wq.sum()


def cp(k, n, a=0.01):
    lo = np.where(k > 0, beta.ppf(a / 2, k, n - k + 1), 0.0)
    hi = np.where(k < n, beta.ppf(1 - a / 2, k + 1, n - k), 1.0)
    return lo, hi


for R in (2000, 4000, 6000, 8000, 12000):
    k = np.arange(R + 1); lo, hi = cp(k, R)
    below = hi < 0.92            # directional: wholly below the floor
    notin = ~((lo >= 0.92) & (hi <= 0.98))  # witness8's rule: not inside the band
    pb = sum(w * binom.pmf(k, R, p)[below].sum() for w, p in zip(wq, 0.910 + 0.006 * x))
    pn = sum(w * binom.pmf(k, R, p)[notin].sum() for w, p in zip(wq, 0.910 + 0.006 * x))
    p910 = binom.pmf(k, R, 0.910)[below].sum()
    print(f"R = {R:6d}: mutation arm fails, not-inside rule {pn:.4f}; wholly-below rule {pb:.4f} "
          f"(at exactly 0.910: {p910:.4f})")
