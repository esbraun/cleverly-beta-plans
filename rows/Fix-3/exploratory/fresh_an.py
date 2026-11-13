"""Rev 2 exploratory: candidate intervals on the sim_fresh.py outputs.

Usage: python fresh_an.py <out.parquet>
Columns as in scale_compare.py, plus id_t_cap5 (t at max(nu, 5), nothing withheld but
constant cells), id_t_own (t at the fit's own df, nothing withheld) and floored_z (normal
coverage of the fits a df floor of 5 would withhold); the df is over the carrying rows: nu = 2m/(kappa_m - 1),
K = m/kappa_m. Constant cells (estimate within 1e-3 of a bound) are misses in every column.
"""
import sys, numpy as np, pandas as pd
from scipy import stats
z = stats.norm.ppf(.975)
def tq(nu): return stats.t.ppf(.975, np.maximum(nu, 1.0))
d = pd.read_parquet(sys.argv[1]); rows = []
for nm, g in d.groupby("name", sort=False):
    g = g[np.isfinite(g.se) & (g.se > 0)]
    e, se, t, k, m = g.est.values, g.se.values, g.truth.values, g.kappa_m.values, g.m.values
    nu = np.where(k > 1, 2 * m / np.maximum(k - 1, 1e-12), np.inf); K = m / k
    bounded = np.isfinite(g.lo.values[0])
    lo, hi = (g.lo.values[0], g.hi.values[0]) if bounded else (np.nan, np.nan)
    const = ((e - lo < 1e-3) | (hi - e < 1e-3)) if bounded else np.zeros(len(g), bool)
    held = (nu < 5) | const
    cid = lambda q: np.abs(e - t) <= q * se
    r = dict(name=nm, R=len(g), sd=e.std(ddof=1), se_ratio=se.mean() / e.std(ddof=1),
             med_nu=np.median(nu), q10_nu=np.quantile(nu, .1), held=held.mean(), const=const.mean(),
             id_z=(cid(z) & ~const).mean(), id_tm=(cid(tq(nu)) & ~held).mean(),
             id_tm_shown=cid(tq(nu))[~held].mean(),
             id_t_cap5=(cid(tq(np.maximum(nu, 5))) & ~const).mean(), id_t_own=(cid(tq(nu)) & ~const).mean(),
             floored_z=cid(z)[(nu < 5) & ~const].mean() if ((nu < 5) & ~const).any() else np.nan,
             id_tk5=(cid(tq(np.maximum(K, 5))) & ~const).mean(),
             id_z_lowmiss=np.mean(e - z * se > t), id_z_highmiss=np.mean(e + z * se < t))
    if bounded:
        x = np.clip((e - lo) / (hi - lo), 1e-9, 1 - 1e-9); xt = (t - lo) / (hi - lo)
        le, lt = np.log(x / (1 - x)), np.log(xt / (1 - xt)); lse = se / ((hi - lo) * x * (1 - x))
        cl = lambda q: np.abs(le - lt) <= q * lse
        r.update(lg_z=(cl(z) & ~const).mean(), lg_z_nonconst=cl(z)[~const].mean(),
                 lg_tm=(cl(tq(nu)) & ~held).mean(), lg_tm_shown=cl(tq(nu))[~held].mean(),
                 lg_tm_nofloor=(cl(tq(nu)) & ~const).mean())
    rows.append(r)
pd.set_option("display.width", 250)
print(pd.DataFrame(rows).round(4).T.to_string())
