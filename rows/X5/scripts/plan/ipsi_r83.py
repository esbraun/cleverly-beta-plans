"""Plan rev 8.3 (review 10 major 1), extended in rev 8.4 (review 11 minor 1): the IPSI calibration
R = the need over both legs, at least 8,000.

For each R, the largest common row c at which the 22-row SE leg (5.1's band rule, true SE ratio
1) passes with at least 0.95, and the IPSI worst-case cost at that R (5.4, rev 8.5: 379,700 n = 2000
equivalents at R = 8,000, plus 2 laws x (R - 8,000) gated fits, at 2.5 s a fit), against the
280 CPU-hour budget.
Rev 8.4 adds the coverage leg (a 99% Clopper-Pearson interval inside (0.92, 0.98)) and the joint
need: the smallest multiple of 400, at least 8,000, at which the SE and coverage legs of the 22
rows together pass with at least 0.95, at each row's c and screened coverage, with the coverage
part capped at 15,600 (the budget's R).
Usage: ipsi_r83.py"""
import numpy as np
from scipy.stats import beta, binom, norm

Z99 = norm.ppf(0.995)


def family(R, c, rows=22):
    s = np.sqrt(c / R)
    return (norm.cdf(0.07 / s - Z99) - norm.cdf(-0.07 / s + Z99)) ** rows


def cmax(R):
    cs = np.arange(0.40, 4.0, 0.001)
    ok = [c for c in cs if family(R, c) >= 0.95]
    return max(ok)


for R in (8000, 10000, 12000, 14000, 15600, 16000):
    worst = 379_700 + 2 * (R - 8000)
    print(f"R = {R:6,}: 22 rows covered up to c = {cmax(R):.2f}; worst case {worst:,} "
          f"equivalents = {worst * 2.5 / 3600:.1f} CPU-h")
Rb = max(R for R in range(8000, 40001, 400) if (379_700 + 2 * (R - 8000)) * 2.5 / 3600 <= 280)
print(f"largest R within 280 CPU-h: {Rb:,} (covers c up to {cmax(Rb):.2f})")


def cov_row(p, R):
    k = np.arange(R + 1)
    lo = np.where(k > 0, beta.ppf(0.005, k, R - k + 1), 0.0)
    hi = np.where(k < R, beta.ppf(0.995, k + 1, R - k), 1.0)
    return float(binom.pmf(k, R, p)[(lo > 0.92) & (hi < 0.98)].sum())


def se_row(R, c):
    s = np.sqrt(c / R)
    return norm.cdf(0.07 / s - Z99) - norm.cdf(-0.07 / s + Z99)


def need(cs, ps, cap=15_600):
    """Joint need; the coverage part alone is capped at `cap`."""
    def se_fam(R):
        return float(np.prod([se_row(R, max(0.572, c)) for c in cs]))
    def cov_fam(R):
        return float(np.prod([cov_row(p, R) for p in ps]))
    R_se = next(R for R in range(8000, 80001, 400) if se_fam(R) >= 0.95)
    R = R_se
    while R < cap and se_fam(R) * cov_fam(R) < 0.95:
        R += 400
    return max(R_se, R)


print("joint need, 22 rows at c = 0.572, k rows at screened coverage p, the rest at 0.95:")
for k in (2, 6):
    for p in (0.940, 0.936, 0.934, 0.932, 0.930, 0.928):
        R = need([0.572] * 22, [p] * k + [0.95] * (22 - k))
        print(f"  k = {k}, p = {p:.3f}: R = {R:,}")
print(f"  22 rows at c = 1.5, coverage 0.95: R = {need([1.5] * 22, [0.95] * 22):,}")
