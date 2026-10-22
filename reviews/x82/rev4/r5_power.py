"""Rev 4: per-trial power of the placebo t and subset rho rules at the default R = 5 and opt-in R = 20."""
import numpy as np
from scipy import optimize, stats

for R in (5, 20):
    df = R - 1
    c = stats.t.ppf(0.975, df)
    power = lambda d: stats.nct.sf(c, df, d * np.sqrt(R))
    d95 = optimize.brentq(lambda d: power(d) - 0.95, 0.01, 4)
    print(f"placebo R={R}: shift for per-trial power 0.95 = {d95:.3f} permutation SD")
    lo, hi = stats.chi2.ppf(0.025, df), stats.chi2.ppf(0.975, df)
    for k in (0.5, 2, 0.25, 4, 0.2, 5):
        p = stats.chi2.sf(hi * k * k, df) + stats.chi2.cdf(lo * k * k, df)
        print(f"  subset R={R}, reported SE x{k:g}: per-trial power {p:.3f}")
