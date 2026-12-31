import numpy as np
from scipy.stats import binom as B,t
from scipy.special import expit,logit
n=20050
p=.1-(.01*12400+.06*75)/n
d=75/n*.54*(1-.04/.095)
u=np.linspace(.42,.58,3201)
a=[]
for k in range(1550,2201):
 j=np.arange(int(.3*k),int(.7*k))
 h=j/k
 z=t.ppf(.975,k-1)*np.sqrt(k*(k+1)/(k-1)/(.01*n*(n-1)*h*(1-h)))
 lo=np.searchsorted(expit(logit(h)+z),u[1:])+j[0]
 hi=np.searchsorted(expit(logit(h)-z),u[:-1],side='right')+j[0]-1
 a.append(min((B.cdf(hi,k,b)-B.cdf(lo-1,k,b)).min()
              for b in (u[:-1]-d,u[1:]+d)))
a=np.minimum.accumulate(a[::-1])[::-1]
c=a@B.pmf(np.arange(1550,2201),n,p)-B.sf(2200,n,.095)
bad=B.sf(75,n,50/n)+B.cdf(11599,n,12000/n)+B.sf(12400,n,12000/n)
bad+=B.sf(4,n,2/n)+B.cdf(1599,n,1882/n)+2*np.exp(-2*1600*.04**2)
print(p,d,c,bad,5*B.cdf(359,400,c))
