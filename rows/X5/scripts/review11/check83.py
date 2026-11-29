"""Review 11 of X5 plan rev 8.3: independent checks of the IPSI calibration R rule of 5.4.

1. The largest common row c that R covers (22-row SE leg at true SE ratio 1, pass >= 0.95), by
   bisection on the closed form, against ipsi_r83.txt.
2. The 5.4 cost arithmetic (central, R_max, worst, and the 280 CPU-h ceiling on R).
3. The "no anti-conservative finite-sample red" argument at the sized R: at any R where the
   family passes with >= 0.95, twice the SE interval's half-width is below 0.07, for every c.
4. The coverage leg (exact Clopper-Pearson 99% lower end >= 0.92) by true coverage p and R,
   per row and for k rows, to see whether it is monotone in R and where it binds.
Usage: check83.py"""
import numpy as np
from scipy.stats import beta, binom, norm

Z = norm.ppf(0.995)


def se_row(R, c, t=1.0):
    s = np.sqrt(c / R)
    return max(0.0, norm.cdf((1.07 - t) / s - Z) - norm.cdf((0.93 - t) / s + Z))


def cmax(R, rows=22):
    lo, hi = 0.01, 10.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if se_row(R, mid) ** rows >= 0.95 else (lo, mid)
    return lo


print("1. c covered by R (22 rows, SE leg, ratio 1):")
for R in (8000, 12000, 15600, 16000):
    print(f"   R = {R:6,}: c <= {cmax(R):.3f}")

print("2. cost (n = 2000 equivalents, 2.5 s a fit):")
central_82 = 8000 + 8000 + 154_800 + 8000 + 4000 + 20_500 + 2000 + 2000 + 8000
central = central_82 + 8000  # calibration 2 x 8,000 instead of 2 x 4,000
rmax = central + 27 * (5600 - 4400)
worst = rmax + 108_000 + 24_000
h = lambda e: e * 2.5 / 3600
print(f"   rev 8.2 central {central_82:,}; rev 8.3 central {central:,} = {h(central):.1f} h")
print(f"   at R_max {rmax:,} = {h(rmax):.1f} h; worst {worst:,} = {h(worst):.1f} h")
rb = max(R for R in range(8000, 40001, 400) if h(worst + 2 * (R - 8000)) <= 280)
print(f"   largest R within 280 h: {rb:,} ({worst + 2 * (rb - 8000):,} = "
      f"{h(worst + 2 * (rb - 8000)):.1f} h), covers c <= {cmax(rb):.3f}")

print("3. twice the SE half-width at the smallest R (multiple of 400, >= 8,000) passing at c:")
for c in (0.572, 1.0, 1.24, 2.0, 3.0, 5.0):
    R = 8000
    while se_row(R, c) ** 22 < 0.95:
        R += 400
    print(f"   c = {c:5.3f}: R = {R:6,}, 2 * half-width = {2 * Z * np.sqrt(c / R):.4f}")


def cov_row(R, p):
    k = np.arange(R + 1)
    lower = np.where(k > 0, beta.ppf(0.005, np.maximum(k, 1), R - k + 1), 0.0)
    upper = np.where(k < R, beta.ppf(0.995, k + 1, np.maximum(R - k, 1)), 1.0)
    ok = (lower >= 0.92) & (upper <= 0.98)
    return float(binom.pmf(k, R, p)[ok].sum())


print("4. coverage leg pass per row, and for k rows, by true coverage p and R:")
for p in (0.928, 0.930, 0.932, 0.934, 0.936):
    cells = []
    for R in (8000, 12000, 16000, 24000):
        q = cov_row(R, p)
        cells.append(f"R {R:6,}: {q:.3f} (k=2 {q**2:.3f}, k=6 {q**6:.3f})")
    print(f"   p {p:.3f}: " + "; ".join(cells))
