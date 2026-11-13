"""Rev 2 exploratory: what the df floor withholds once the arm mean is on the logit scale.

Usage: python floor_under_logit.py <dir holding the rev 1 ladder parquet outputs>
For the boundary arm mean ey[1][V=2] at n = 500, 1,000, 2,000: among fits with moment df below
5 (constant cells excluded), the coverage of the logit-scale interval under the normal reference
and under t at the fit's own df; and the same intervals' coverage among the shown fits.
"""
import sys, numpy as np, pandas as pd
from scipy import stats
D = sys.argv[1]; z = stats.norm.ppf(.975)
for f, n in (("l500", 500), ("l1000", 1000), ("strat_in", 2000)):
    g = pd.read_parquet(f"{D}/{f}.parquet"); g = g[g.name == "ey[1][V=2]"]
    m = g.nnz.values; km = g.kappa.values * m / n
    nu = 2 * m / np.maximum(km - 1, 1e-12); K = m / km
    e, se, t = g.est.values, g.se.values, g.truth.values
    const = (e > 0.999) | (e < 0.001)
    x = np.clip(e, 1e-9, 1 - 1e-9); le = np.log(x / (1 - x)); lt = np.log(t / (1 - t))
    lse = se / (x * (1 - x))
    cz = np.abs(le - lt) <= z * lse
    ct = np.abs(le - lt) <= stats.t.ppf(.975, np.maximum(nu, 1)) * lse
    ct5 = np.abs(le - lt) <= stats.t.ppf(.975, np.maximum(nu, 5)) * lse
    ck5 = np.abs(le - lt) <= stats.t.ppf(.975, np.maximum(K, 5)) * lse
    fl = (nu < 5) & ~const; sh = (nu >= 5) & ~const
    print(f"n={n} const={const.mean():.3f} floored={fl.mean():.3f} | floored: logit-z {cz[fl].mean():.3f} "
          f"logit-t(own df) {ct[fl].mean():.3f} | shown: logit-z {cz[sh].mean():.4f} logit-t {ct[sh].mean():.4f} "
          f"| non-constant: logit-z {cz[~const].mean():.4f} logit-t(max(nu,5)) {ct5[~const].mean():.4f} "
          f"logit-t(max(K,5)) {ck5[~const].mean():.4f} | lower/upper miss logit-z {np.mean((le-z*lse>lt)&~const):.4f}/{np.mean((le+z*lse<lt)&~const):.4f}")
