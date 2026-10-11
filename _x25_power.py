import numpy as np
from scipy.stats import beta, binom
def cp_power(p, R, lo=0.92, hi=0.98, conf=0.99):
    k = np.arange(R+1); a=(1-conf)/2
    low = np.where(k>0, beta.ppf(a, k, R-k+1), 0.0)
    up = np.where(k<R, beta.ppf(1-a, k+1, R-k), 1.0)
    ok = (low >= lo) & (up <= hi)
    return float(binom.pmf(k[ok], R, p).sum())
for R in (2400, 4000, 6000):
    print(R, [round(cp_power(p, R),4) for p in (0.935, 0.94, 0.945)])
