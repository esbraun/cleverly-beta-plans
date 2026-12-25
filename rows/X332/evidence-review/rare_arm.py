"""How often a rare arm sits in exactly two folds (M2), and what the fit then does."""
import numpy as np, sys
from small_fits import *
P = []
for n, pa, V in ((200,.03,5),(300,.03,5),(500,.01,5),(500,.015,3),(1000,.01,5),(1000,.005,10),(2000,.003,10)):
    miss = one = 0
    for s in range(2000):
        r = np.random.default_rng(s); a = r.random(n) < pa; f = r.permutation(n) % V
        k = np.unique(f[a]).size
        miss += k == 2; one += k < 2
    print(n, pa, V, "treated in exactly two folds", miss/2000, "in fewer", one/2000)
