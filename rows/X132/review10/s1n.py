"""Review 10: S1N pass probabilities and the B-reduction tail count."""
from scipy.stats import beta, binom

def largest_pass(R, ceil):
    k = 0
    while beta.ppf(0.99, k + 2, R - k - 1) <= ceil:
        k += 1
    return k  # largest k with upper bound <= ceil

R, ceil = 10_000, 0.01875
k = largest_pass(R, ceil)
print("S1N largest passing count", k, "ub", beta.ppf(0.99, k + 1, R - k))
for p in (0.0125, 0.0130, 0.0140, 0.0150, 0.0160, 0.0170, 0.0198):
    print(f"  pass prob at {p}: {binom.cdf(k, R, p):.4f}")
# Prototype rate 0.0140 over 3,000 draws (42 rejections): 99% CP interval
print("prototype 42/3000 CI", beta.ppf(0.01, 42, 3000 - 42 + 1), beta.ppf(0.99, 43, 3000 - 42))
# P0-d records the fallback over 2,000 draws: half-width at 0.014
k2 = 28
print("P0-d 28/2000 CI", beta.ppf(0.01, k2, 2000 - k2 + 1), beta.ppf(0.99, k2 + 1, 2000 - k2))
# Expected draws in the tail at the threshold alpha/m
for m in (4, 6):
    for B in (max(2000, 400 * m), 200 * m):
        print(f"m={m} B={B}: expected tail draws {B * 0.05 / m:.1f}; largest finding k {(B + 1 - 1) // (20 * m) - 1 if (B + 1) % (20 * m) == 0 else (B) // (20 * m) - 1 + (1 if (B + 1) > 20 * m * ((B) // (20 * m)) else 0)}")
# finding iff 20 m (1+k) < B+1 ; largest k
for m, B in ((4, 2000), (4, 800), (4, 1000)):
    ks = [k for k in range(B) if 20 * m * (1 + k) < B + 1]
    print(f"m={m} B={B}: findings at k<= {max(ks)}")
print("--- R sweep")
for R in (10_000, 20_000, 40_000):
    k = largest_pass(R, 0.01875)
    print(R, k, {p: round(binom.cdf(k, R, p), 3) for p in (0.014, 0.015, 0.016)})
print("product 0.94 * S1N:", {p: round(0.94 / 0.99999 * binom.cdf(156, 10_000, p), 3) for p in (0.0125, 0.014, 0.015)})
print("--- S3 member-level gate at R=3200")
k = largest_pass(3200, 0.01875)
print(k, binom.cdf(k, 3200, 0.0125))
