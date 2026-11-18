"""Rev 3.5 pass probabilities: Jeffreys beta-binomial predictive for count clauses, and the
whole-study product.  usage: passprob35.py"""
import numpy as np
from scipy import stats, special

def bb_cdf(c, m, k, M):
    """P(at most c events in m draws) under Beta(k+.5, M-k+.5)."""
    a, b = k + 0.5, M - k + 0.5
    return float(sum(np.exp(special.gammaln(m + 1) - special.gammaln(j + 1) - special.gammaln(m - j + 1)
                            + special.betaln(j + a, m - j + b) - special.betaln(a, b)) for j in range(c + 1)))

def at_least(c, m, k, M):  # P(at least c successes of m) given k successes of M
    return 1 - bb_cdf(c - 1, m, k, M)

arm = 2 * stats.norm.cdf(0.07 * np.sqrt(2 * 3200) - 2.576) - 1
print("arm SE-ratio clause at 3,200: %.4f; 9 arms %.4f; 10 arms %.4f" % (arm, arm ** 9, arm ** 10))
for M in (300, 435, 1500, 3000):
    print("none of 30 above, from 0 of %d: %.4f" % (M, bb_cdf(0, 30, 0, M)))
for k, M in ((1, 3000), (2, 3000), (3, 3000)):
    print("none of 30 above, from %d of %d: %.4f" % (k, M, bb_cdf(0, 30, k, M)))
print("C cluster at least 26 of 30 warn, from 299 of 300: %.5f; from 2990 of 3000: %.5f" % (at_least(26, 30, 299, 300), at_least(26, 30, 2990, 3000)))
print("GT at most 6 of 220 warn, from 0 of 2600: %.6f; from 2 of 2600: %.6f" % (bb_cdf(6, 220, 0, 2600), bb_cdf(6, 220, 2, 2600)))
