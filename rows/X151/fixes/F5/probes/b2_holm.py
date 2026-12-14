"""Single-bin detection under Holm at the rev 4 family sizes (exact binomial, no simulation).

A bin of n replicates is rejected first when its coverage p-value P(X <= x | 0.95) is below 0.01/m.
"""
from scipy.stats import binom

for m in (106, 238):
    for n in (400, 1000, 2000):
        a = 0.01 / m
        x = int(binom.ppf(a, n, 0.95))
        while binom.cdf(x, n, 0.95) >= a:
            x -= 1
        det = ", ".join(f"{p}: {binom.cdf(x, n, p):.3f}" for p in (0.92, 0.90))
        print(f"m={m} n={n}: P(detect) at true {det}")
