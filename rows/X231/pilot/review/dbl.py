import numpy as np
from cleverly.inference.influence import make_estimate
rng=np.random.default_rng(1);G,m=200,5;ic=rng.normal(size=G*m);cl=np.repeat(np.arange(G),m)
e=make_estimate('x',0.,ic,n=G*m,cluster=cl,scale='difference',alpha=.05,rule_widened=False,outcome_family='gaussian')
s=np.bincount(cl,ic);print('library/plain cluster variance, equal clusters',e.variance/((s-s.mean())**2).sum()*(G*m)**2,'G/(G-1)=',G/(G-1))
