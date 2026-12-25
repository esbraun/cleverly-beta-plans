import numpy as np
from scipy.stats import norm
from scipy.optimize import brentq
def pw(D,n,K,r,k,delta=.75,crit=None,quad=False):
    z=norm.isf(.025/K) if crit is None else crit
    s=np.sqrt(2*D*K*r/np.sqrt(n)+2*k*K*K/n); sd=np.sqrt(2*D*r/np.sqrt(n)+k*K/n)
    thr=delta+z*s if not quad else delta+1.96*np.sqrt(2*D*r/np.sqrt(n)+2*k*K/n)
    return norm.sf((thr-D)/sd)
cov=lambda D:norm.cdf(1.96-D)-norm.cdf(-1.96-D)
def need(p,*a,**k): return brentq(lambda D:pw(D,*a,**k)-p,.76,200)
for K in(2,5,10):
  for rho in(1,3,10):
    r=(rho+1/rho)/2; row=[]
    for n in(1000,5000,50000):
        d5,d8=need(.5,n,K,r,2),need(.8,n,K,r,2); row.append('%.1f/%.1f cov %.2f/%.2f'%(d5,d8,cov(d5),cov(d8)))
    print('K',K,'ratio',rho,' | '.join(row))
print('k=20 K5 ratio1',[round(need(.5,n,5,1,k),2) for n,k in((5000,6),(50000,21))])
print('quadrature K5',[(n,round(need(.8,n,5,1,2,quad=True),2)) for n in(1000,5000,50000)])
print('joint-normal crit 1.96, K5',[(n,round(need(.8,n,5,1,2,crit=1.96),2)) for n in(1000,5000,50000)])
print('delta .5 K5',[(n,round(need(.8,n,5,1,2,delta=.5),2)) for n in(1000,5000,50000)])
print('cov',[(D,round(cov(D),2)) for D in(.75,1,1.5,2,2.5,3,4)])
# minimum n for D to be found with 80%
for K in(2,5,10):print('n needed K',K,[(D,int(brentq(lambda ln:pw(D,np.exp(ln),K,1,2)-.8,3,40) and np.exp(brentq(lambda ln:pw(D,np.exp(ln),K,1,2)-.8,3,40)))) for D in(1.,1.25,1.5,2,2.5,3)])
