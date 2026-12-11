import numpy as np
from scipy.stats import norm
from cleverly.learners.density import ConditionalDensity, bin_edges, bin_occupancy, default_density_bins
from cleverly.dose_response import equivalent_kernel
for n in (1000,2000,4000):
  res=[]
  for seed in range(1000,1010):
    rng=np.random.default_rng(seed)
    w1=rng.normal(size=n); w2=rng.binomial(1,.4,n); m=2.5+0.6*w1-0.5*w2; a=m+rng.normal(size=n)
    K=default_density_bins(n); e=bin_edges(a,K)
    cdf=norm.cdf(e[None,1:-1]-m[:,None])
    cdf=np.column_stack([np.zeros(n),cdf,np.ones(n)])
    p=np.diff(cdf,axis=1)
    d=ConditionalDensity(p,e,bin_occupancy(a,e),None)
    for (h,a0) in [(0.8,4.0),(1.2,4.0),(0.8,3.5),(0.8,4.25)]:
      w=equivalent_kernel(a,a0,h,(0.5,4.5))
      Ht=w/norm.pdf(a,m,1); Hr=w/d.density_at(a)
      kt=np.abs(Ht).sum()**2/(Ht**2).sum(); kr=np.abs(Hr).sum()**2/(Hr**2).sum()
      used=w!=0
      rel=np.abs(d.density_at(a)[used]/norm.pdf(a[used],m[used],1)-1)
      res.append((h,a0,kt,kr,np.median(rel),rel.max()))
  r=np.array(res)
  print(n,"bins",K,"nedges",len(e))
  for key in [(0.8,4.0),(1.2,4.0),(0.8,3.5),(0.8,4.25)]:
    s=r[(r[:,0]==key[0])&(r[:,1]==key[1])]
    print("  ",key,"kish true-g %.1f read-g %.1f  med|rel err| %.4f max %.3f"%(s[:,2].mean(),s[:,3].mean(),s[:,4].mean(),s[:,5].max()))
