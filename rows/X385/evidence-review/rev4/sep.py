"""Does R, the largest standard error a yes/no level can hide over today's, separate the laws of widen.py? Saturated means."""
import numpy as np
from scipy.special import logit
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../probes/rev1"))
from widen import bound
g=np.random.default_rng(2)
print("law | flat draws | R 10% 50% 90% | shown at R<=1.05: share, coverage | at 1.1 | at 1.2 | today")
for name,N,r,m,p,H,big in [("a tenth treated",360,.2,16,.05,2.25,1),("half treated",200,.2,100,.03,2,1),("sparse, risk .5",3000,.0023,4,.5,6,1),("sparse, risk .3",3000,.01,6,.3,6,1),("sparse, background .1",3000,.1,4,.5,20,1),("overlap stress",400,.5,6,.5,30,1),("one row of weight 40",400,.5,400,.001,5.67,40)]:
    c=np.full(m,float(H)); q=np.full(m,p)
    if big>1: c[0],q[0]=H*big,.5
    x=g.binomial(N,r,200000); x=x[(x>0)&(x<N)]; D=N+c.sum(); e=x/D; tr=(N*r+np.sum(c*q))/D
    V=x*(1-x/N); hit=np.abs(logit(e)-logit(tr))*e*(1-e)<=1.96*np.sqrt(V)/D; R=np.sqrt(1+bound(c)/V)
    print(name,"|",round(float(np.prod(1-q)),4),"|",*np.quantile(R,[.1,.5,.9]).round(3),"|",*[f"{(R<=k).mean():.3f}, {hit[R<=k].mean() if (R<=k).any() else float('nan'):.3f} |" for k in (1.05,1.1,1.2)],round(hit.mean(),3))
