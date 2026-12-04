"""Pass probabilities of plan-B rev B3 5.2's gates (99% one-sided CP, upper <= 1.5a, lower >= 0.4a)
and of plan-C rev C3 5.2's family-wise gate (upper <= 0.075 only)."""
import numpy as np
from scipy.stats import beta, binom

def bounds(x, R):
    up = beta.ppf(0.99, x + 1, R - x) if x < R else 1.0
    lo = beta.ppf(0.01, x, R - x + 1) if x > 0 else 0.0
    return lo, up

def pass_prob(a, R, true, two_sided=True):
    hi = int(min(R, 3 * true * R + 50 * np.sqrt(true * R) + 50))
    xs = np.arange(0, hi)
    lo_up = [bounds(x, R) for x in xs]
    ok = np.array([(lo >= 0.4 * a or not two_sided) and up <= 1.5 * a for lo, up in lo_up])
    return float(binom.pmf(xs, R, true)[ok].sum())

print("B (ii) cumulative gate at 0.05/m, exact reference, R by the plan's rule")
for m in range(4, 31):
    R = 40000 if m <= 20 else 60000
    print(f"  m={m:2d} R={R} pass={pass_prob(0.05/m, R, 0.05/m):.3f}")
print("B (ii) at LB3's measured redraw ratio 0.87 and the B2 interval ends 0.49, 1.41 (m=20, R=40000)")
for r in (0.49, 0.6, 0.87, 1.2, 1.41):
    print(f"  ratio={r}: pass={pass_prob(0.0025, 40000, r*0.0025):.3f}")
print("B (i) family-wise gate at 0.05 two-sided, by true FWER and R")
for R in (2000, 10000, 40000):
    for p in (0.05, 0.04, 0.03, 0.025, 0.02, 0.015):
        print(f"  R={R:5d} FWER={p:.3f} two-sided={pass_prob(0.05, R, p):.3f} upper-only={pass_prob(0.05, R, p, False):.3f}")
print("C reference gate at 0.0125, R=10000: exact", round(pass_prob(0.0125, 10000, 0.0125), 3),
      "; chi-square at 0.91x (B2 steep law)", round(pass_prob(0.0125, 10000, 0.91*0.0125), 3))
