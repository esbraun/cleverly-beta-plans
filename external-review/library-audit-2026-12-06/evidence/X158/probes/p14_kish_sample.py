import numpy as np
from cleverly.dose_response import equivalent_kernel
from scipy.stats import norm
rng=np.random.default_rng(5)
for (h,a0) in [(0.8,4.0),(1.2,4.0)]:
  ks=[]; sdratio=[]
  for r in range(2000):
    n=2000
    w1=rng.normal(size=n); w2=rng.binomial(1,.4,n); m=2.5+0.6*w1-0.5*w2
    a=m+rng.normal(size=n)
    H=equivalent_kernel(a,a0,h,(0.5,4.5))/norm.pdf(a,m,1)
    ks.append(H.__abs__().sum()**2/(H**2).sum())
  ks=np.array(ks); print(h,a0,"sample Kish mean",ks.mean().round(1),"median",np.median(ks).round(1),"P(>=50)",(ks>=50).mean().round(3))
