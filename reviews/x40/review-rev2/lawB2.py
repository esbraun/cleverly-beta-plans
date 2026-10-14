"""X40 rev 2: retuned laws B and B' (S1). Checks every design share the plan asserts."""
import numpy as np
from scipy.stats import norm, truncnorm
rng = np.random.default_rng(40_02)
N = 1_000_000
SD = 1.2  # an SD, not a variance
def expit(x): return 1 / (1 + np.exp(-x))
def tn(mu, lo, hi, u):
    a, b = norm.cdf((lo - mu) / SD), norm.cdf((hi - mu) / SD)
    return mu + SD * norm.ppf(a + u * (b - a))
w1 = truncnorm.rvs(-2.5, 2.5, size=N, random_state=rng)
w2 = (rng.random(N) < 0.5).astype(float)
u = 6 + 2 * w2
mu1 = u - 1.6 + 0.4 * w1
a1 = tn(mu1, 0, u, rng.random(N))
l2 = (rng.random(N) < expit(-0.8 + 0.3 * a1 - 0.5 * w1)).astype(float)
mu2 = u - 1.9 + 0.3 * (a1 - (u - 1.6)) + 0.6 * l2 - 0.3 * w1
a2c = tn(mu2, 0, u, rng.random(N))
p = expit(-1.4 + 0.4 * l2 + 0.2 * w1)
ATOM = 3.0
import sys
SCALE = float(sys.argv[1]) if len(sys.argv) > 1 else 0.65
atom = rng.random(N) < p
a2b = np.where(atom, ATOM, a2c)  # law B'
print("law B")
print(f"  P2 binding share P(A >= u-1): node1 {np.mean(a1 >= u-1):.3f}, node2 {np.mean(a2c >= u-1):.3f}  (assert >= 0.20)")
for name, a in (("node1", a1), ("node2", a2c)):
    d = np.where(a < 3, a + 1, a - 1.5)
    print(f"  P4 {name}: assigned mass in the two-branch overlap [1.5, 4): {np.mean((d >= 1.5) & (d < 4)):.3f}  (assert >= 0.30)")
# outcome probabilities: exact bounds over the support box (W1 in [-2.5, 2.5], A in [0, 8])
grid = np.linspace(0, 8, 801)
q2 = 0.4 * grid - 0.03 * grid**2
lo = -2 + 0 + q2.min() + 0 - 0.75
hi = -2 + 0.2 * 8 + q2.max() + 0.5 + 0.75
print(f"  outcome probability exact bounds [{expit(lo):.3f}, {expit(hi):.3f}]  (assert inside [0.05, 0.95])")
print("law B' (atom at 3 at node 2)")
print(f"  p(h) exact range [{expit(-1.4 - 0.5):.3f}, {expit(-1.4 + 0.4 + 0.5):.3f}]  (assert inside [0.1, 0.4]); mean {p.mean():.3f}")
pre = np.mean(~atom & (a2c < ATOM / SCALE))
print(f"  P5 max(3, {SCALE} a): continuous mass in the preimage [0, {ATOM/SCALE:.2f}): {pre:.3f}  (assert >= 0.20 of all rows)")
frac_c = np.where(True, norm.cdf((ATOM / SCALE - mu2) / SD) - norm.cdf(-mu2 / SD), 0) / (norm.cdf((u - mu2) / SD) - norm.cdf(-mu2 / SD))
ratio = (p + (1 - p) * frac_c) / p
print(f"  atom ratio r(3|h) = (p + (1-p) F_c(3/SCALE|h)) / p: mean {ratio.mean():.2f}, share of rows with r > 2: {np.mean(ratio > 2):.3f}, max {ratio.max():.2f}")
print(f"  P5 assigned mass at the atom: {np.mean(atom | (a2c < ATOM / SCALE)):.3f}")
