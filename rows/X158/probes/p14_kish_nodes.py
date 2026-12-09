import numpy as np
from cleverly.dose_response import equivalent_kernel
from scipy.stats import norm
rng=np.random.default_rng(6)
x,wq=np.polynomial.legendre.leggauss(64)
for (h,a0) in [(0.8,4.0),(1.2,4.0)]:
  lo,hi=a0-h,4.5; a=0.5*(hi-lo)*x+0.5*(hi+lo); da=0.5*(hi-lo)*wq
  w=equivalent_kernel(a,a0,h,(0.5,4.5)); m1=np.sum(np.abs(w)*da)
  ks=[]
  for r in range(1000):
    n=2000; w1=rng.normal(size=n); w2=rng.binomial(1,.4,n); m=2.5+0.6*w1-0.5*w2
    inv=(1/norm.pdf(a[None,:],m[:,None],1)).mean(0)
    ks.append(n*m1**2/np.sum(w**2*inv*da))
  ks=np.array(ks); print(h,a0,"node-based Kish mean",ks.mean().round(1),"median",np.median(ks).round(1),"P(>=50)",(ks>=50).mean())
