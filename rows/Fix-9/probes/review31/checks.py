"""Review 3.1: recompute Table 5b, the cluster_warning pass probabilities, the calibration-arm pass
probabilities and the coverage implied by a remainder bias b (in SE units)."""
import numpy as np
from scipy import stats
from scipy.stats import norm
p = lambda k, M, m, c: stats.betabinom.cdf(c, m, k + .5, M - k + .5)
print('T 2/20 ->', round(p(2, 20, 20, 2), 3), 'B 1/10', round(p(1, 10, 20, 2), 3), 'G 2/60', round(p(2, 60, 20, 2), 3), 'U 0/10', round(p(0, 10, 20, 2), 3))
print('3.0: G', round(p(0, 60, 20, 0), 3), 'T', round(p(0, 20, 20, 0), 3), 'B', round(p(0, 10, 20, 0), 3))
print('20k 0/2', round(p(0, 2, 10, 1), 3))
fam = 1
for k, M in [(2, 60), (2, 20), (0, 20), (0, 30), (1, 10), (0, 10)]: fam *= p(k, M, 20, 2)
for M in [60, 20, 20, 30, 10, 10]: fam *= p(0, M, 20, 0)
fam *= p(0, 2, 10, 1) ** 4
print('family', round(fam, 4))
print('C >=26/30 given 20/20:', round(stats.betabinom.sf(25, 30, 20.5, 0.5), 3))
print('GT <=6/220 given 0/80:', round(stats.betabinom.cdf(6, 220, 0.5, 80.5), 3))
for R in (2400, 2800, 3200):
    a = 2 * norm.cdf(0.07 * np.sqrt(2 * R) - 2.576) - 1
    print(R, round(a, 4), round(a ** 10, 3), round(a ** 5, 3))
cov = lambda b: norm.cdf(1.96 - b) - norm.cdf(-1.96 - b)
for b in (0.27, 0.42, 0.5, 0.6, 0.74, 0.9): print('bias', b, 'coverage', round(cov(b), 4))
