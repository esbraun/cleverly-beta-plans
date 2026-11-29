import glob,sys,collections
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit, logit
def odds(p):
    p=np.clip(p,1e-9,1-1e-12); return p/(1-p)
def simplex(loss,k):
    res=minimize(loss,np.full(k,1/k),method="SLSQP",bounds=[(0,1)]*k,constraints=({"type":"eq","fun":lambda v:v.sum()-1},))
    v=np.clip(res.x,0,None); return v/v.sum()
res=collections.defaultdict(list)
stacks={"dose":["hist_gradient_boosting","random_forest","lasso","dso_c1","dso_c100"],
        "dose+mle":["hist_gradient_boosting","random_forest","lasso","dso_c1","dso_c100","sieve_mle"]}
for f in sorted(glob.glob(sys.argv[1])):
    d=np.load(f); names=list(d["names"]); po,pp,t=d["p_obs"],d["p_pol"],d["truth"]; n=len(t)
    key=f.split("_")[-3]+"_"+f.split("_")[-2]
    y=np.r_[np.zeros(n),np.ones(n)]
    def ll(q):
        q=np.clip(q,1e-9,1-1e-9); return -np.mean(y*np.log(q)+(1-y)*np.log(1-q))
    for s,mem in stacks.items():
        cols=[names.index(m) for m in mem]
        P=np.clip(np.vstack([po[:,cols],pp[:,cols]]),1e-6,1-1e-6); L=logit(P)
        w=simplex(lambda v: ll(P@v),len(cols)); q=P@w
        res[(key,s,"prob")].append((np.mean((odds(q[:n])-t)**2), np.mean(odds(q[:n])**2)/np.mean(t**2), ll(q), w[-1]))
        w=simplex(lambda v: ll(expit(L@v)),len(cols)); q=expit(L@w)
        res[(key,s,"logit")].append((np.mean((odds(q[:n])-t)**2), np.mean(odds(q[:n])**2)/np.mean(t**2), ll(q), w[-1]))
    k=names.index("sieve_mle"); q=np.r_[po[:,k],pp[:,k]]
    res[(key,"mle alone","")].append((np.mean((odds(q[:n])-t)**2), np.mean(odds(q[:n])**2)/np.mean(t**2), ll(q), 1))
for k,v in sorted(res.items()):
    v=np.array(v); print(f"{k[0]:8s} {k[1]:10s} {k[2]:6s} n={len(v)} mse {np.median(v[:,0]):.3f} second {np.median(v[:,1]):.3f} [{v[:,1].min():.2f},{v[:,1].max():.2f}] risk {v[:,2].mean():.4f} last-member weight {v[:,3].mean():.2f}")
