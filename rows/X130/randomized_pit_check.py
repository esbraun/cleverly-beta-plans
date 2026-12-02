import numpy as np
from scipy import stats
rng=np.random.default_rng(3); n=400000
# 1. discrete: heterogeneous Poisson forecasts, eqs (1)-(2)
mu=rng.gamma(2,2,size=n)           # each unit its own forecast
x=rng.poisson(mu); v=rng.uniform(size=n)
Px=stats.poisson.cdf(x,mu); Pxm1=np.where(x>=1,stats.poisson.cdf(x-1,mu),0.0)
u=Pxm1+v*(Px-Pxm1)                  # (1) for x>=1, (2) u=v P_0 for x=0
print('discrete randomized PIT: KS p=%.3f, decile masses'%stats.kstest(u,'uniform').pvalue, np.round(np.histogram(u,bins=10,range=(0,1))[0]/n,4))
u0=Px  # plain (non-randomized) PIT is not uniform
print('plain PIT decile masses',np.round(np.histogram(u0,bins=10,range=(0,1))[0]/n,4))
# non-randomized mean PIT, eq (3)-(5): E Fbar(u) = u
def Fbar(u,Pm,P):
    return np.clip((u-Pm)/(P-Pm),0,1)
for uu in [0.1,0.35,0.7]:
    print(' Fbar(%.2f) mean = %.4f'%(uu,Fbar(uu,Pxm1,Px).mean()))
# 2. mixed: point mass at 0 (prob pi) + exponential(rate lam) on (0,inf)
pi=rng.uniform(0.1,0.6,size=n); lam=rng.uniform(0.5,2,size=n)
pos=rng.uniform(size=n)>pi
x=np.where(pos,rng.exponential(1/lam),0.0)
F=lambda t: np.where(t>=0,pi+(1-pi)*(1-np.exp(-lam*np.maximum(t,0))),0.0)
Fx=F(x); Fxm=np.where(x>0,Fx,0.0)   # left limit: =F(x) if no atom at x (x>0), =0 at x=0
u=Fxm+rng.uniform(size=n)*(Fx-Fxm)
print('mixed randomized PIT: KS p=%.3f'%stats.kstest(u,'uniform').pvalue, np.round(np.histogram(u,bins=10,range=(0,1))[0]/n,4))
