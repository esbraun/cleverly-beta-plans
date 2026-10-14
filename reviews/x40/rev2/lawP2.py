"""X40 rev 2: retuned pricing law P (S2), tau = 5. Binding shares of the up and down plans per node."""
import sys
import numpy as np
from scipy.stats import norm, truncnorm
UP, DOWN, SD = (float(v) for v in sys.argv[1:4]) if len(sys.argv) > 3 else (1.12, 0.85, 1.5)
rng = np.random.default_rng(40_03)
N = 1_000_000
def expit(x): return 1 / (1 + np.exp(-x))
def tn(mu, lo, hi, u):
    a, b = norm.cdf((lo - mu) / SD), norm.cdf((hi - mu) / SD)
    return mu + SD * norm.ppf(a + u * (b - a))
def lower(l): return 4.0 + 2.0 * l
def upper(l): return 8.0 + 2.0 * l
w1 = truncnorm.rvs(-2.5, 2.5, size=N, random_state=rng)
a = np.full(N, 6.0); l = np.zeros(N); centre_prev = np.full(N, 6.0)
print(f"up {UP}, down {DOWN}, SD {SD}")
for t in range(1, 6):
    l = (rng.random(N) < expit(0.3 + 0.6 * w1 - 0.35 * (a - centre_prev) + 0.8 * l)).astype(float)
    lo, hi = lower(l), upper(l)
    centre = 6.0 + 2.0 * l
    a = tn(centre + 0.3 * (a - centre_prev) + 0.3 * w1, lo, hi, rng.random(N))
    centre_prev = centre
    up_bind = np.mean(UP * a > hi)
    down_bind = np.mean(DOWN * a < lo)
    print(f"t={t}: P(L=1) {l.mean():.3f}; up binding P({UP} A > u) {up_bind:.3f}; down binding P({DOWN} A < l) {down_bind:.3f}")
