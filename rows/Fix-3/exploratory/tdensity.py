"""Rev 4 (finding A-4): density of the studentized statistic |T| = |est - truth| / se near the
normal critical value 1.96, relative to the normal density, on the continuous-outcome diagnosis
laws (and the binary ones for contrast).  The audit's coverage-shift function g(nu) is about
2 f(1.96) (t_nu - z); this ratio says how far a normal f understates it.  Reads rev 1 / rev 2
parquets only.  Usage: python tdensity.py <dir>"""
import sys, numpy as np, pandas as pd
from scipy import stats
D = sys.argv[1]; z = stats.norm.ppf(.975); h = 0.15
print(f"{'law':18s}{'estimand':22s}{'R':>6s}{'f(1.96)/phi':>13s}{'  P(z<|T|<z+.3) / normal':>26s}")
for f, names in [("fresh_student", ["ey[1][V=2]", "ate[V=2]"]), ("fresh_lognormal06", ["ey[1][V=2]", "ate[V=2]"]),
                 ("fresh_lognormal", ["ey[1][V=2]", "ate[V=2]"]), ("idmsm", ["msm[a][V=2]", "msm[W][V=2]"]),
                 ("strat_in", ["ey[0][V=2]", "ate[V=2]"]), ("logitmsm", ["msm[a][V=2]"])]:
    d = pd.read_parquet(f"{D}/{f}.parquet")
    for nm in names:
        g = d[(d.name == nm) & np.isfinite(d.se) & (d.se > 1e-6)]
        T = np.abs(g.est - g.truth).to_numpy() / g.se.to_numpy()
        fhat = np.mean(np.abs(T - z) < h) / (2 * h) / 2      # density of the signed statistic at +-1.96
        band = np.mean((T > z) & (T < z + .3)) / (2 * (stats.norm.cdf(z + .3) - stats.norm.cdf(z)))
        print(f"{f:18s}{nm:22s}{len(T):6d}{fhat / stats.norm.pdf(z):13.2f}{band:26.2f}")
