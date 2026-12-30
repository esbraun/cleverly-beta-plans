"""Exact chances of the floor of the ladder and of the ceiling of thin_tilt."""
import numpy as np
from scipy.stats import beta,binom
def nf(n,f): k=np.arange(1,n+1); return int(k[beta.ppf(.005,k,n-k+1)>=f].min())
def nc(n,u): k=np.arange(n); return int(k[beta.ppf(.995,k+1,n-k)<=u].max())
k=nf(800,.90); print('ladder floor .90: need',k)
for l,P in [('pilot C2000',.9205),('pooled all',.9413),('committed',.9441),('C8000 pooled',(1902+754)/2800),('P8000 pooled',(1906+758)/2800)]: print(l,round(P,4),binom.sf(k-1,800,P).round(4))
for n in (4000,8000,10000,12000,16000,20000):
    c=nc(n,.98); print('ceiling .98',n,c,[(x,binom.cdf(c,n,x).round(4)) for x in (.96975,.9726,.9738,.9768)])
