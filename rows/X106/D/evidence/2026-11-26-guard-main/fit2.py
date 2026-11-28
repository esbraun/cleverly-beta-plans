exec(open("/tmp/claude-0/-home-user/a566da4c-fe1a-5ac4-a07a-9e55c3b3a005/scratchpad/fit.py").read().split("print(\"kind")[0])
import numpy as np
from scipy.optimize import linprog
rows=[]
for k,c,p in cells:
    r=rss.get((c.estimator,c.n,c.n_times,c.folds,c.bins,1))
    bare=predicted_bytes(replace(c,adaptive_density=False))
    rows.append((k,c,p,r["rise"] if r else None,bare))
def solve(fn, train, rss_floor=1.0):
    # pred = bare + MARGIN*(k0 + a*fn)
    A=[];b=[];obj=np.zeros(2)
    for k,c,p,rise,bare in rows:
        if k not in train: continue
        x=np.array([MARGIN, MARGIN*fn(c)])
        A.append(-x); b.append(bare-MARGIN*p)
        if rise: A.append(-x); b.append(bare-rss_floor*rise)
        obj+=x/p
    res=linprog(obj,A_ub=A,b_ub=b,bounds=[(0,None),(0,None)])
    return res.x
for nm in ["ntrb2","ntrTb2","nTb2"]:
    fn=forms[nm]
    for train in [("fit",),("fit","held")]:
        k0,a=solve(fn,train)
        out=[]
        for k,c,p,rise,bare in rows:
            pred=bare+MARGIN*(k0+a*fn(c))
            out.append((k,pred/p,pred/rise if rise else None,c.n,c.n_times,c.folds,c.bins))
        print(nm,train,"k0=%.1fMiB a=%.2f"%(k0/2**20,a))
        for o in out: print("   %s traced %.2f rss %.2f  n%d T%d F%d b%d"%o)
