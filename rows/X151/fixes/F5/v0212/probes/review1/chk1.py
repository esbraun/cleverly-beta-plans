import math, numpy as np
from scipy import stats
print("t/1.96", {v: round(stats.t.ppf(.975,v)/1.959964,3) for v in (9,10,11,12,13,15,20,25,35)})
def lo99(k,n): return stats.beta.ppf(0.005,k,n-k+1) if k>0 else 0
def pp(n,p,bar=0.935):
    ks=np.arange(n+1); lo=stats.beta.ppf(0.005,np.maximum(ks,1),n-ks+1); ok=(ks>0)&(lo>=bar)
    return stats.binom.pmf(ks,n,p)[ok].sum()
for n in (366,1500,1514,3000,17000):
    print(n,[round(pp(n,p),3) for p in (0.94,0.945,0.95,0.955,0.96)])
for k,n in ((1443,1514),(1477,1546),(1433,1491),(1460,1523),(346,366),(333,352)):
    print(k,n,round(k/n,4),round(lo99(k,n),4))
# pooled dev+held stratum none
print("pooled con",(1443+1433)/(1514+1491), lo99(1443+1433,1514+1491))
