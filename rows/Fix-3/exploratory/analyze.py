import sys, numpy as np, pandas as pd
from scipy import stats
df = pd.read_parquet(sys.argv[1])
popnu = dict(x.split('=',1)[::-1] for x in []) 
def cover(e,se,t,q, bounds=None):
    if bounds is None: return np.abs(e-t)<=q*se
    lo,hi=bounds; x=(e-lo)/(hi-lo); xt=(t-lo)/(hi-lo)
    ok = (x>0)&(x<1)
    le=np.log(x/(1-x)); lt=np.log(xt/(1-xt)); lse=se/((hi-lo)*x*(1-x))
    return np.where(ok, np.abs(le-lt)<=q*lse, np.abs(e-t)<=q*se)
for nm, g in df.groupby('name', sort=False):
    g = g[np.isfinite(g.se)]
    e,se,t = g.est.values, g.se.values, g.truth.values
    b = (-1,1) if ('ate' in nm or 'atc' in nm) else (0,1)
    z=1.959964
    qi = stats.t.ppf(.975, np.maximum(g.nu_iid.values,1)); qr = stats.t.ppf(.975, np.maximum(g.nu_reader.values,1))
    res = dict(R=len(g), se_ratio=se.mean()/e.std(ddof=1), cov_z=cover(e,se,t,z).mean(), cov_iid=cover(e,se,t,qi).mean(), cov_reader=cover(e,se,t,qr).mean(),
      cov_logit_z=cover(e,se,t,z,b).mean(), cov_logit_iid=cover(e,se,t,qi,b).mean(),
      nu_iid_med=np.median(g.nu_iid), nu_iid_q10=np.quantile(g.nu_iid,.1), nu_iid_q90=np.quantile(g.nu_iid,.9), nu_reader_med=np.median(g.nu_reader),
      frac_lt5=np.mean(g.nu_iid<5), widen_med=np.median(qi)/z-1, width_ratio=np.mean(qi*se)/(z*e.std(ddof=1)))
    print(nm.ljust(12), ' '.join(f"{k}={v:.4f}" if isinstance(v,float) else f"{k}={v}" for k,v in res.items()))
    qi2 = stats.t.ppf(.975, np.maximum(g.nu_iid.values,5)); wm = (cover(e,se,t,qi2) & (g.nu_iid.values>=5)).mean()
    print(' '*12, f"withheld_as_miss={wm:.4f} shown_only={cover(e,se,t,qi2)[g.nu_iid.values>=5].mean():.4f}")
