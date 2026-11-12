"""Rev 2 exploratory: interval scale and df rule compared on the rev 1 fits.

Usage: python scale_compare.py <dir holding the rev 1 parquet outputs>
Candidates per fit (bounded = binary-outcome arm mean on [0,1] or difference on [-1,1]):
  id_z     identity scale, normal
  id_tm    identity, t at the moment df 2K/(1-K/m), withheld below 5 (miss)
  id_tk    identity, t at max(Kish,5)
  lg_z     logit (arm mean) / atanh (difference) scale, normal
  lg_tm    logit/atanh, t at the moment df, withheld below 5 (miss)
  id_tc5   identity, t at max(moment df, 5), nothing withheld but constant cells
  rev2     the rev 2 rule: lg_z for a bounded estimate, id_tc5 otherwise
Constant cells (estimate within 1e-3 of a bound) count as misses everywhere.
Coverage is the share of all fits whose shown interval covers (withheld = miss); 'shown' the
shown-only share for the df-withholding rules.
"""
import sys, numpy as np, pandas as pd
from scipy import stats
D = sys.argv[1]
SETS = [("strat_in", 2000, True), ("l1000", 1000, True), ("l500", 500, True),
        ("sdr", 2000, False), ("comp", 2000, False), ("marma", 2000, False),
        ("idmsm", 2000, False), ("logitmsm", 2000, False)]
z = stats.norm.ppf(.975)
def tq(nu): return stats.t.ppf(.975, np.maximum(nu, 1.0))
rows = []
for f, n, has_nnz in SETS:
    d = pd.read_parquet(f"{D}/{f}.parquet")
    for nm, g in d.groupby("name", sort=False):
        g = g[np.isfinite(g.se)]
        e, se, t, kap = g.est.values, g.se.values, g.truth.values, g.kappa.values
        m = g.nnz.values if has_nnz else np.full(len(g), n)
        km = kap * m / n
        K = m / km
        nu = np.where(km > 1, 2 * m / np.maximum(km - 1, 1e-12), np.inf)
        msm = nm.startswith("msm")
        diff = nm.startswith(("ate", "atc"))
        lo, hi = ((-1, 1) if diff else (0, 1))
        const = (~np.full(len(g), msm)) & ((e - lo < 1e-3) | (hi - e < 1e-3))
        held = (nu < 5) | const
        def cov_id(q): return np.abs(e - t) <= q * se
        if msm:
            lgcov = lambda q: cov_id(q)
        else:
            x = np.clip((e - lo) / (hi - lo), 1e-9, 1 - 1e-9); xt = (t - lo) / (hi - lo)
            le, lt = np.log(x / (1 - x)), np.log(xt / (1 - xt))
            lse = se / ((hi - lo) * x * (1 - x))
            lgcov = lambda q: np.abs(le - lt) <= q * lse
        r = dict(set=f, name=nm, R=len(g), med_nu=np.median(nu), held=held.mean(),
                 id_z=(cov_id(z) & ~const).mean(),
                 id_tm=(cov_id(tq(nu)) & ~held).mean(), id_tm_shown=cov_id(tq(nu))[~held].mean(),
                 id_tk=(cov_id(tq(np.maximum(K, 5))) & ~const).mean(),
                 lg_z=(lgcov(z) & ~const).mean(),
                 lg_tm=(lgcov(tq(nu)) & ~held).mean(), lg_tm_shown=lgcov(tq(nu))[~held].mean(),
                 id_tc5=(cov_id(tq(np.maximum(nu, 5))) & ~const).mean())
        r["rev2"] = r["id_tc5"] if msm else r["lg_z"]
        r["const"] = const.mean()
        rows.append(r)
out = pd.DataFrame(rows)
pd.set_option("display.width", 250)
print(out.round(4).to_string(index=False))
