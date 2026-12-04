"""Pass probability of plan C2 5.2's gate (99% one-sided CP: upper <= 1.5a, lower >= 0.4a)
for a reference whose true member-level rate equals the gate level a, at the R of each row."""
import numpy as np
from scipy.stats import beta, binom

def bounds(x, R):
    up = beta.ppf(0.99, x + 1, R - x) if x < R else 1.0
    lo = beta.ppf(0.01, x, R - x + 1) if x > 0 else 0.0
    return lo, up

def pass_prob(a, R, true=None):
    true = a if true is None else true
    xs = np.arange(0, int(min(R, 20 * a * R + 200)))
    ok = np.array([(lambda lo, up: lo >= 0.4 * a and up <= 1.5 * a)(*bounds(x, R)) for x in xs])
    return float(binom.pmf(xs, R, true)[ok].sum())

for R in (4000, 10000, 40000, 100000):
    for m in (1, 4, 10, 20, 50, 200):
        a = 0.05 / m
        print(f"R={R:6d} m={m:3d} a'={a:.5f} pass at exact size={pass_prob(a, R):.3f}")
# R needed for 0.95 pass at exact size
for m in (4, 10, 20, 50, 200):
    a = 0.05 / m
    for R in (2000, 5000, 10000, 20000, 40000, 80000, 160000, 320000):
        if pass_prob(a, R) >= 0.95:
            print(f"m={m}: R={R} gives >= 0.95"); break
