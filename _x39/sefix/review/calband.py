import glob, json, math
import numpy as np
from scipy.stats import norm
S="/home/claude/cleverly-beta-plans/_x39/sefix/draws"
def load(mode):
    rows=[]
    for f in sorted(glob.glob(f"{S}/{mode}*.jsonl")):
        rows+=[(f,json.loads(x)) for x in open(f)]
    rows.sort(key=lambda r:r[1]["replicate"]); return rows
grid=np.linspace(0.05,0.001,99)
for mode in ("band","switch"):
    rows=load(mode); t=np.array(rows[0][1]["truth"]); ok=[]; alphas=[]
    for f,r in rows:
        d=np.load(f.replace(".jsonl",f"_draws_{r['replicate']}.npz")); p=d["psi"].astype(float)
        psi=np.array(r["psi"]); a=np.array(r["accel"]); B=len(p)
        z0=norm.ppf(np.clip((p<psi).mean(0)+0.5*(p==psi).mean(0),1/(B+1),B/(B+1)))
        ps=np.sort(p,0)
        chosen=None
        for al in grid:
            lo_l=norm.cdf(z0+(z0+norm.ppf(al/2))/(1-a*(z0+norm.ppf(al/2))))
            hi_l=norm.cdf(z0+(z0+norm.ppf(1-al/2))/(1-a*(z0+norm.ppf(1-al/2))))
            lo=np.quantile(p,lo_l[None,:],axis=0).diagonal() if False else np.array([np.quantile(p[:,j],lo_l[j]) for j in range(p.shape[1])])
            hi=np.array([np.quantile(p[:,j],hi_l[j]) for j in range(p.shape[1])])
            frac=((p>=lo)&(p<=hi)).all(1).mean()
            if frac>=0.95:
                chosen=(lo,hi,al); break
        if chosen is None: chosen=(p.min(0),p.max(0),0)
        lo,hi,al=chosen; alphas.append(al); ok.append(((lo<=t)&(t<=hi)).all())
    print(mode, "calibrated BCa band joint coverage", np.mean(ok).round(4), "median pointwise alpha", np.median(alphas).round(4))
