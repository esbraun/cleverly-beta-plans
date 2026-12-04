from scipy.stats import beta, binom
import numpy as np
def ceil_pass(R, rate, c=0.075):
    k = np.arange(R+1); ub = beta.ppf(0.99, k+1, R-k); kmax = k[ub <= c].max()
    return kmax, binom.cdf(kmax, R, rate)
def floor_pass(R, rate, f=0.5):
    k = np.arange(1, R+1); lb = beta.ppf(0.01, k, R-k+1); kmin = k[lb >= f].min()
    return kmin, binom.sf(kmin-1, R, rate)
for r in (0.054, 0.057, 0.040, 0.06, 0.065): print('ceil', r, ceil_pass(5000, r))
print('floor', floor_pass(5000, 0.99), floor_pass(5000, 0.6))
