import sys, numpy as np, pandas as pd
from scipy import stats
d = pd.read_parquet(sys.argv[1]); print(d.columns.tolist())
g = d[d.name=="msm[a][V=2]"]; print("R", len(g))
e, se, t = g.est.values, g.se.values, g.truth.values
cols=g.columns
if "kappa_m" in cols: k=g.kappa_m.values; m=g.m.values
else: m=g.nnz.values; k=g.kappa.values*m/g.n.values if "n" in cols else g.kappa.values*m/2000
nu=2*m/np.maximum(k-1,1e-12); z=stats.norm.ppf(.975)
zz=(e-t)/se
print("SD %.4f robustSD(IQR) %.4f meanSE %.4f -> SE ratio %.3f, robust ratio %.3f"%(e.std(ddof=1), stats.iqr(e)/1.349, se.mean(), se.mean()/e.std(ddof=1), se.mean()/(stats.iqr(e)/1.349)))
print("excess kurtosis of est %.2f, skew %.2f"%(stats.kurtosis(e), stats.skew(e)))
print("corr(|e-t|, se) %.3f"%np.corrcoef(np.abs(e-t),se)[0,1])
tc=stats.t.ppf(.975,np.maximum(nu,5))
print("cov z %.4f capped t %.4f  oracle-SD z %.4f"%((np.abs(zz)<=z).mean(), (np.abs(zz)<=tc).mean(), (np.abs(e-t)<=z*e.std(ddof=1)).mean()))
for lo,hi in [(0,10),(10,20),(20,40),(40,1e9)]:
    s=(nu>=lo)&(nu<hi); 
    if s.sum(): print(f"nu in [{lo},{hi}): share {s.mean():.3f} cov z {(np.abs(zz)<=z)[s].mean():.3f} cov t {(np.abs(zz)<=tc)[s].mean():.3f}")
print("q10/50/90 nu", np.quantile(nu,[.1,.5,.9]).round(1))
