"""Parity rule against an independent LP, random knots, labels, weights, degrees 1-5, plus fractional labels."""
import sys; sys.path.insert(0,str(__import__('pathlib').Path(__file__).resolve().parents[1]/'probes'))
import numpy as np
from scipy.optimize import linprog
import retry
g=np.random.default_rng(7); bad=0; c={}
for t in range(6000):
    d=g.integers(1,6); K=g.integers(1,10); v=np.sort(g.choice(np.linspace(-1,1,21),K,replace=False))
    n=g.integers(K,3*K+1); i=np.r_[np.arange(K),g.integers(0,K,n-K)]
    y=g.choice([0.,1.,.5],n,p=[.47,.47,.06])
    if g.random()<.6: y=np.where(y==.5,.5,(np.sin(g.uniform(1,6)*v[i]+g.uniform(0,6))>0)*1.)
    Z=np.vander(v[i],d+1,increasing=True)
    try: retry.check(v[i],y,d); r='ok'
    except Exception as e: r=str(e)
    # maximise sum of signed margins; separated iff > 0
    s=np.where(y==1,1,-1.); pure=y!=.5
    A=-(Z*s[:,None])[pure]; E=Z[~pure]
    obj=A.sum(0) if pure.any() else np.zeros(d+1)
    q=linprog(obj,A_ub=A if pure.any() else None,b_ub=np.zeros(pure.sum()) if pure.any() else None,A_eq=E if len(E) else None,b_eq=np.zeros(len(E)) if len(E) else None,bounds=[(-1,1)]*(d+1),method='highs')
    lp='separation' if -q.fun>1e-7 else ('collinear' if K<=d else 'ok')
    c[r,lp]=c.get((r,lp),0)+1
print(c)
