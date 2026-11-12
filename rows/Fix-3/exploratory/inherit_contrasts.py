"""Rev 3 (findings A2, B1): contrast rows of plan 2.8 recomputed under the inheritance rule.
A contrast ate[V=2] is withheld when either arm mean it reads sits at a constant cell.  The
constant-cell flag is the exploratory proxy (arm estimate within 1e-3 of a bound; its rate
matches the exact constant-cell probability, empty_cell_prob.out).  Reads rev 1/rev 2 parquets
only.  Usage: python inherit_contrasts.py <dir>"""
import sys, numpy as np, pandas as pd
from scipy import stats
D = sys.argv[1]; z = stats.norm.ppf(.975)
def nu_from(g, n, has_nnz, fresh):
    if fresh:
        k = g.kappa_m.values; m = g.m.values
    else:
        m = g.nnz.values if has_nnz else np.full(len(g), n); k = g.kappa.values * m / n
    return np.where(k > 1, 2 * m / np.maximum(k - 1, 1e-12), np.inf)
print("set      n    R  arm1_const arm0_const | id_z   rev1   lg_z   lg_t  | rev3 miss  rev3 shown | contrast covers at const")
for f, n, has_nnz, fresh in [("strat_in", 2000, True, False), ("l1000", 1000, True, False),
                             ("l500", 500, True, False), ("fresh_rare", 2000, False, True)]:
    d = pd.read_parquet(f"{D}/{f}.parquet"); d = d[np.isfinite(d.se)]
    piv = {nm: g.set_index("seed") for nm, g in d.groupby("name")}
    seeds = piv["ate[V=2]"].index.intersection(piv["ey[1][V=2]"].index)
    a = piv["ate[V=2]"].loc[seeds]; e1 = piv["ey[1][V=2]"].loc[seeds].est.values
    c1 = (e1 < 1e-3) | (e1 > 1 - 1e-3)
    if "ey[0][V=2]" in piv:  # the ladder parquets (l500, l1000) did not record ey[0]
        e0 = piv["ey[0][V=2]"].reindex(seeds).est.values; c0 = (e0 < 1e-3) | (e0 > 1 - 1e-3)
    else:
        c0 = np.zeros(len(seeds), bool)
    const = c1 | c0
    e, se, t = a.est.values, a.se.values, a.truth.values
    nu = nu_from(a, n, has_nnz, fresh)
    idz = np.abs(e - t) <= z * se
    rev1 = (np.abs(e - t) <= stats.t.ppf(.975, np.maximum(nu, 1)) * se) & (nu >= 5) & ~const
    x = np.clip((e + 1) / 2, 1e-12, 1 - 1e-12); xt = (t + 1) / 2
    le, lt = np.log(x / (1 - x)), np.log(xt / (1 - xt)); lse = se / (2 * x * (1 - x))
    lg = np.abs(le - lt) <= z * lse
    lgt = np.abs(le - lt) <= stats.t.ppf(.975, np.maximum(nu, 5)) * lse
    print(f"{f:9s}{n:5d}{len(e):5d}  {c1.mean():.4f}     {c0.mean():.4f}   | {idz.mean():.4f} {rev1.mean():.4f} {lg.mean():.4f} {lgt.mean():.4f} |"
          f" {(lg & ~const).mean():.4f}    {lg[~const].mean():.4f}    | {lg[const].sum()}/{const.sum()}")
