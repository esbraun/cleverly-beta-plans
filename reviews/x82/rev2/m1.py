"""X82 rev 2, M1: trial counts for size and power cells."""
from scipy import stats
import numpy as np

def cp_upper(k, N, a):  # one-sided upper limit at confidence 1-a
    return 1.0 if k == N else stats.beta.ppf(1 - a, k + 1, N - k)
def cp_lower(k, N, a):
    return 0.0 if k == 0 else stats.beta.ppf(a, k, N - k + 1)
def kmax(N, a, bound=0.07):
    lo, hi = 0, N
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if cp_upper(mid, N, a) <= bound: lo = mid
        else: hi = mid - 1
    return lo
def size_N(K, fwer=0.05, family_pass=0.90, p=0.05):
    a = fwer / K; target = family_pass ** (1 / K)
    for N in range(1000, 20001, 100):
        k = kmax(N, a)
        if stats.binom.cdf(k, N, p) >= target:
            return N, k, a, stats.binom.cdf(k, N, p), stats.binom.cdf(k, N, p) ** K, stats.binom.cdf(k, N, 0.07)
print("size cells: one-sided CP upper at 1-0.05/K <= 0.07; family pass >= 0.90 at true size 0.05")
for K in (1, 28, 51, 79):
    N, k, a, pc, pf, p07 = size_N(K)
    print(f"  K={K}: N={N}, reject count allowed <= {k}, per-cell level {a:.2e}, per-cell pass {pc:.5f}, family pass {pf:.4f}, P(pass | true size 0.07) {p07:.2e}")
# per-cell only (no multiplicity), for comparison
for N in (2600, 3000):
    k = kmax(N, 0.01); print(f"  no multiplicity, 99% one-sided, N={N}: pass {stats.binom.cdf(k, N, 0.05):.4f}")

print("power cells: one-sided CP lower at 1-0.05/P >= 0.80; per-cell pass >= 0.99 at true power 0.90")
def power_N(P, true=0.90, floor=0.80):
    a = 0.05 / P
    for N in range(100, 5001, 50):
        kmin = next(k for k in range(N + 1) if cp_lower(k, N, a) >= floor)
        pp = 1 - stats.binom.cdf(kmin - 1, N, true)
        if pp >= 0.99: return N, kmin, pp
for P in (12, 20, 30):
    print(f"  P={P}:", power_N(P))

R = 20; df = R - 1; c = stats.t.ppf(0.975, df)
def t_power(delta):  # delta = mu/sigma per draw
    nc = np.sqrt(R) * delta
    return stats.nct.sf(c, df, nc) + stats.nct.cdf(-c, df, nc)
print(f"placebo t rule, R=20, critical t_19 = {c:.4f}")
for target in (0.90, 0.95):
    lo, hi = 0.0, 3.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if t_power(mid) < target else (lo, mid)
    print(f"  power {target} needs conditional shift >= {hi:.3f} permutation SDs")
for d in (0.5, 0.75, 1.0): print(f"  shift {d} SD: power {t_power(d):.4f}")
# subset two-sided chi2 rule at alpha/2 each tail, R=20
lo_c, hi_c = stats.chi2.ppf(0.025, df), stats.chi2.ppf(0.975, df)
for rho in (2.0, 1.5, 0.5, 0.67):
    pw = stats.chi2.sf(hi_c / rho**2, df) + stats.chi2.cdf(lo_c / rho**2, df)
    print(f"subset rule, rho={rho}: power {pw:.4f}")
z = stats.norm.ppf(0.975); zb = stats.norm.ppf(0.90)
print(f"negative control: power 0.90 needs |bias|/SE >= {z + zb:.3f}; 0.95 needs {z + stats.norm.ppf(0.95):.3f}")
