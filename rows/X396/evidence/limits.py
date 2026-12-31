"""Binomial decisions for two-sided Wilson intervals. No simulated draws."""
from math import ceil, floor, sqrt
from scipy.stats import binom, norm, chi2

z = norm.isf(.025)


def bounds(n, p):
    d = z * sqrt(n*p*(1-p))
    return ceil(n*p-d)-1, floor(n*p+d)+1


def tails(n, p, truth, low):
    a, b = bounds(n, p)
    below, above = binom.cdf(a, n, truth), binom.sf(b-1, n, truth)
    return (below, above) if low else (above, below)


for n in (200, 1000, 3000):
    for p in (.9, .925):
        print(n, p, "strictly below / above", *bounds(n, p))
for p, low, rates in [(.90, True, [.85,.86,.87,.9,.925]),
                      (.925, False, [.9,.925,.95,.965,.98]),
                      (.9, False, [.9,.935,.95])]:
    print("floor", p, "want", "below" if low else "above")
    for truth in rates:
        yes, no = tails(1000, p, truth, low)
        more, stop = tails(3000, p, truth, low)
        print(truth, "first pass, fail, uncertain, fresh pass, overall pass",
              *(f"{v:.8g}" for v in (yes,no,1-yes-no,more,yes+(1-yes-no)*more)))
for n in (1000,3000):
    # Gaussian spread approximation with fixed mean SE.
    lo, hi = (chi2.ppf([.025,.975],n-1)/(n-1))**.5
    print(n, "ratio CI factors", lo, hi, "clear point range", .93/lo, 1.07/hi)
    for r in (1,1.02):
        print("approx ratio pass", r, chi2.cdf((n-1)*(r*lo/.93)**2,n-1)
              - chi2.cdf((n-1)*(r*hi/1.07)**2,n-1))
