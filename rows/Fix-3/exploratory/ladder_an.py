import sys, numpy as np, pandas as pd
from scipy import stats
from size import cp
df = pd.read_parquet(sys.argv[1]); n = int(sys.argv[2]); z = 1.959964
for nm, g in df.groupby('name', sort=False):
    g = g[np.isfinite(g.se)]
    m = g.nnz.values; km = g.kappa.values*m/n
    nu = np.where(m < n, 2*m/np.maximum(km-1, 1e-9), g.nu_iid.values)
    e, se, t = g.est.values, g.se.values, g.truth.values
    covn = np.abs(e-t) <= z*se
    q = stats.t.ppf(.975, np.maximum(nu, 5)); covt = np.abs(e-t) <= q*se
    w = nu < 5; R = len(g)
    k = int(w.sum()); kc = int(covn[w].sum())
    print(nm, f"R={R} se_ratio={se.mean()/e.std(ddof=1):.3f} normal={covn.mean():.4f} withheld_share={w.mean():.4f} "
          f"withheld_as_miss={(covt & ~w).mean():.4f} shown_only={covt[~w].mean():.4f} nu_med={np.median(nu):.1f} "
          f"nu_q10={np.quantile(nu,.1):.1f} nu_q90={np.quantile(nu,.9):.1f} withheld_normal_cov={kc}/{k} CP99={cp(kc,k) if k else None} "
          f"median_t_over_z_minus1={np.median(stats.t.ppf(.975,np.maximum(nu,1)))/z-1:.4f}")
