# widening of the limits with the level: MOVER at r<=.3
import sys;sys.path.insert(0,".")
import numpy as np
from cand import mover
rng=np.random.default_rng(0);N=400000
qs=np.linspace(.05,8,160);bad={}
p1=expit=1/(1+np.exp(-rng.uniform(-7,7,N)));p0=1/(1+np.exp(-rng.uniform(-7,7,N)))
s1=np.sqrt(p1*(1-p1))*10**rng.uniform(-3,-.3,N);s0=np.sqrt(p0*(1-p0))*10**rng.uniform(-3,-.3,N);r=rng.uniform(-1,.3,N)
pl=ph=None;b=np.zeros(N,bool);b95=np.zeros(N,bool)
for q in qs:
    l,h=mover(p1,s1,p0,s0,r,q)
    if pl is not None:
        x=(l>pl+1e-9)|(h<ph-1e-9);b|=x
        if q<3: b95|=x
    pl,ph=l,h
print("share not monotone, any level",b.mean(),"below z=3",b95.mean(),"min r there",r[b].min() if b.any() else None)
z=(s1/p1/(1-p1)<.5)&(s0/p0/(1-p0)<.5);print("with both logit SE<.5:",b[z].mean(),b95[z].mean(),z.sum())
