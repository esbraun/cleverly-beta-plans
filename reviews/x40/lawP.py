"""Plan law P (tau = 5): binding shares of 'up 5%' (cap at the support upper) and 'down 10% floored at 2'."""
import numpy as np
from scipy.stats import norm
rng = np.random.default_rng(9)
N = 1_000_000
def expit(x): return 1/(1+np.exp(-x))
def tn(mu, lo, hi, u):
    lo_c, hi_c = norm.cdf(lo-mu), norm.cdf(hi-mu)
    return mu + norm.ppf(lo_c + u*(hi_c-lo_c))
w1 = rng.standard_normal(N); a = np.full(N, 6.0); l = np.zeros(N)
for t in range(1, 6):
    l = (rng.random(N) < expit(0.3 + 0.6*w1 - 0.35*(a-6) + 0.8*l)).astype(float)
    hi = 8 + 2*l
    a = tn(4 + 0.3*a + 0.8*l + 0.4*w1, 2.0, hi, rng.random(N))
    print(f"t={t}: P(L=1) {l.mean():.3f}; up-5% held share P(1.05 A > u) {np.mean(1.05*a > hi):.3f}; floor-binding share P(A < 2/0.9) {np.mean(a < 2/0.9):.4f}")
