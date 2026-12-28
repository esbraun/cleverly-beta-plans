"""Coverage of the draws: today, with C, and with two known scales (constant MSE; the plan's rescaling)."""
import sys, numpy as np, pandas as pd, regimen_copy as R
for f in sys.argv[1:]:
    d=pd.read_csv(f); e=d.psi-d.truth; C=np.maximum(d.exactg,0); v=d["var"]
    half=np.arange(len(d))%2==0; mse=(e**2).mean()
    const=np.where(half,(e[~half]**2).mean(),(e[half]**2).mean())
    groups=[("all",np.ones(len(d),bool))]
    if (d.low_rows>=0).all(): groups+=[("package accepts g_bounds .01",d.low_rows==0)]
    if d.t1.any() or d.t2.any(): groups+=[("interval shown",~(d.t1|d.t2)),("withheld",d.t1|d.t2)]
    for g,m in groups:
        k=int(m.sum())
        if k<20: print(f,g,k); continue
        cov=lambda x:R.covers(d.psi[m],np.asarray(x)[m],d.truth[m]).mean()
        c=cov(v+C); print(f"{f[:-4]:11s} {g:30s} n={k:5d} today {cov(v):.4f} after {c:.4f} (se {np.sqrt(c*(1-c)/k):.4f}) constMSE {cov(const):.4f} rescaled {cov(v*mse/v.mean()):.4f}"
          f" ratio today {np.sqrt(v[m]).mean()/e[m].std():.3f} after {np.sqrt((v+C)[m]).mean()/e[m].std():.3f} bias/sd {e[m].mean()/e[m].std():+.3f} needed {(e[m]**2).mean()/v[m].mean()-1:.3f} added {d.exactg[m].mean()/v[m].mean():.3f} clipped {C[m].mean()/v[m].mean():.3f} C<0 {(d.exactg[m]<0).mean():.3f} SE/today {np.sqrt((v+C)/v)[m].mean():.3f}")
