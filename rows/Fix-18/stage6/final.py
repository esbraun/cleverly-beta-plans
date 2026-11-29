"""Summaries for the plan: plug-in and second-order second moments of members and stacks."""
import glob,sys,collections
import numpy as np
from scipy.optimize import minimize
def odds(p):
    p=np.clip(p,1e-9,1-1e-12); return p/(1-p)
def simplex(loss,k):
    res=minimize(loss,np.full(k,1/k),method="SLSQP",bounds=[(0,1)]*k,constraints=({"type":"eq","fun":lambda v:v.sum()-1},))
    v=np.clip(res.x,0,None); return v/v.sum()
BASE=["hist_gradient_boosting","random_forest","lasso","dso_c1","dso_c100"]
res=collections.defaultdict(list)
for f in sorted(glob.glob(sys.argv[1])):
    d=np.load(f); names=list(d["names"]); po,pp,t=d["p_obs"],d["p_pol"],d["truth"]; n=len(t)
    key=f.split("_")[-3]+" n="+f.split("_")[-2]
    y=np.r_[np.zeros(n),np.ones(n)]
    def ll(q):
        q=np.clip(q,1e-9,1-1e-9); return -np.mean(y*np.log(q)+(1-y)*np.log(1-q))
    arms={"b28b848 stack":BASE}
    for s in ("sieve_mle","sieve_mle_k10"):
        if s in names:
            arms[f"stack + {s}"]=BASE+[s]; arms[f"{s} alone"]=[s]
    e=np.mean(t**2)
    for arm,mem in arms.items():
        cols=[names.index(m) for m in mem]
        P=np.vstack([po[:,cols],pp[:,cols]])
        w=simplex(lambda v: ll(P@v),len(cols)) if len(cols)>1 else np.ones(1)
        ro,rp=odds(po[:,cols]@w),odds(pp[:,cols]@w)
        res[(key,arm)].append((np.mean((ro-t)**2),np.mean(ro**2)/e,(2*np.mean(rp)-np.mean(ro**2))/e,ro.max()/t.max(),w[-1]))
for k,v in sorted(res.items()):
    v=np.array(v); print(f"{k[0]:9s} {k[1]:26s} draws {len(v)} ratio MSE {np.median(v[:,0]):.3f}  Q plug-in {np.median(v[:,1]):.2f} [{v[:,1].min():.2f}, {v[:,1].max():.2f}]  Q second-order {np.median(v[:,2]):.2f} [{v[:,2].min():.2f}, {v[:,2].max():.2f}]  max/true max {np.median(v[:,3]):.2f}")
