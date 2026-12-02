"""G5/G6 pass probability: Clopper-Pearson-disjoint separation at 200 data sets each.

Usage: passprob.py x_ins n_ins x_ok n_ok. Prints the predictive pass probability over Jeffreys
posteriors (Beta(x+1/2, n-x+1/2)) and the plug-in probability at the point rates."""
import sys
import numpy as np
from scipy.stats import beta
xi, ni, xo, no = map(int, sys.argv[1:5]); N = 200; S = 40000
r = np.random.default_rng(20261202)
L = np.array([beta.ppf(.025, x, N-x+1) if x > 0 else 0. for x in range(N+1)])
H = np.array([beta.ppf(.975, x+1, N-x) if x < N else 1. for x in range(N+1)])
pi = r.beta(xi+.5, ni-xi+.5, S); po = r.beta(xo+.5, no-xo+.5, S)
pred = (L[r.binomial(N, pi)] > H[r.binomial(N, po)]).mean()
plug = (L[r.binomial(N, xi/ni, S)] > H[r.binomial(N, xo/no, S)]).mean()
print(f"ins {xi}/{ni} ok {xo}/{no}: predictive {pred:.3f} plug-in {plug:.3f}")
