"""Clustered SNMM-like one-node slope: shipped cluster variance (CV3 on row shares) on the pure and on the corrected curve."""
import numpy as np
from cleverly.inference.influence import influence_variance
rng=np.random.default_rng(2)
for name,sizes in (('20 equal clusters of 20',np.full(20,20)),('20 unequal clusters',np.r_[np.full(16,10),np.full(4,60)])):
    cl=np.repeat(np.arange(len(sizes)),sizes);n=len(cl);z=rng.binomial(1,.5,n)-.5;z=z-z.mean();S=(z*z).sum()
    M=np.bincount(cl,z*z)/S;f=(1-M[cl])**-.5;p=[];c=[];est=[]
    for _ in range(20000):
        e=rng.normal(size=n)+.7*rng.normal(size=len(sizes))[cl]*np.sign(1);b=(z@e)/S;ic=n*z*(e-z*b)/S
        est.append(b);p.append(influence_variance(ic,cl));c.append(influence_variance(ic*f,cl))
    t=np.var(est);print(name,'variance/true: shipped',round(np.mean(p)/t,3),'with the plan correction',round(np.mean(c)/t,3),'MCSE of truth',round(np.sqrt(2/20000),3))
