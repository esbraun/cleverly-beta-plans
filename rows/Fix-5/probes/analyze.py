import sys, numpy as np, pandas as pd
from scipy.stats import beta
d=pd.read_parquet(sys.argv[1])
def cp(k,n,a=0.01): return (beta.ppf(a/2,k,n-k+1) if k>0 else 0, beta.ppf(1-a/2,k+1,n-k) if k<n else 1)
for (est,name),g in d.groupby(["est","estimand"]):
    err=g.psi-g.truth; R=len(g)
    print(f"--- {est} {name} R={R}  SEratio={g.se.mean()/err.std(ddof=1):.4f} RMS={np.sqrt((g.se**2).mean())/err.std(ddof=1):.4f} corr={np.corrcoef(err,g.se)[0,1]:.3f} warn={(g.rel_sd>0.125).mean():.3f} median kappa={g["kappa"].median():.0f} median skew={g["skew"].median():.2f}")
    q=pd.qcut(g.se,4,labels=False)
    for k in ("wald","pct","bca","bt_eq","bt_sym"):
        cov=((g[k+"_lo"]<=g.truth)&(g.truth<=g[k+"_hi"])); lo=(g[k+"_lo"]>g.truth).mean(); hi=(g[k+"_hi"]<g.truth).mean()
        c=cov.sum(); l,u=cp(c,R)
        w=(g[k+"_hi"]-g[k+"_lo"]).mean()/(2*1.96*g.se.mean())
        print(f"  {k:7s} cov {cov.mean():.4f} [{l:.4f},{u:.4f}] miss_below(lo>truth) {lo:.4f} miss_above {hi:.4f} width/wald {w:.3f} covByQ {[round(cov[q==j].mean(),3) for j in range(4)]}")
# transformed Wald: logit for ey, atanh for ate
from scipy.special import logit, expit
for (est,name),g in d.groupby(["est","estimand"]):
    p=g.psi.to_numpy(); s=g.se.to_numpy(); t=g.truth.to_numpy()
    if name.startswith("ey"):
        L=logit(p); h=1.96*s/(p*(1-p)); lo,hi=expit(L-h),expit(L+h)
    else:
        L=np.arctanh(p); h=1.96*s/(1-p**2); lo,hi=np.tanh(L-h),np.tanh(L+h)
    cov=(lo<=t)&(t<=hi)
    print(f"{est} {name} transformed-Wald cov {cov.mean():.4f} miss_below {(lo>t).mean():.4f} miss_above {(hi<t).mean():.4f}")
