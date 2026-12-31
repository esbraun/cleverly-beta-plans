import numpy as np
from scipy.stats import binom as b,beta
print(beta.ppf([.025,.975],[855,856],[228,227]))
for p in [.5,.75,.8,.9,.92]:
 k=np.arange(42,48)
 print('B',p,b.sf(47,60,p)+b.pmf(k,60,p)@b.sf(95-k,60,p))
for p in [.03,.05,.1,.2]: print('C',p,b.cdf(6,60,p),b.cdf(2,60,p))
for p,q in [(.95,.95),(.95,.92),(.95,.98),(.95,.93),(.95,.94),(.999,.999)]:
 n=4000
 i=np.arange(n+1)
 x=i[b.pmf(i,n,p)>1e-16][:,None]
 y=i[b.pmf(i,n,q)>1e-16]
 a=x/n;d=y/n
 print(p,q)
 for v in [p*(1-p)+q*(1-q),a*(1-a)+d*(1-d),(a+d)*(1-(a+d)/2)]:
  print(((abs(a-d)>3.5*np.sqrt(v/n))*b.pmf(x,n,p)*b.pmf(y,n,q)).sum())
