import numpy as np
from scipy import stats
exec(open('rows/X131/wald_pilot.py').read().split('rng=np.random.default_rng(1)')[0])
def waldt(c,tol):
    n=c.shape[0]; d=c.mean(0)[:-1]-1/B
    z=c[:,:-1]-1/B; S=z.T@z/n
    w,V=np.linalg.eigh(S); keep=w>tol*w.max(); q=V[:,keep].T@d
    return stats.chi2.sf(n*np.sum(q**2/w[keep]),keep.sum()), keep.sum(), w.min()/w.max()
rng=np.random.default_rng(3)
for n in (1000,4000):
 for r in (2.0,4.0):
  res={t:[] for t in (1e-10,1e-6,1e-3)}; conds=[]
  cens=[]
  for _ in range(500):
    x=rng.normal(size=n); T=rng.exponential(1/np.exp(0.5*x)); C=rng.exponential(1/(r*np.exp(0.5*x)))
    t=np.minimum(T,C); d=(T<=C); cens.append(1-d.mean())
    S=np.exp(-np.exp(0.5*x)*t); c=contrib(np.where(d,S,0.0),S)
    for tol in res: p,k,cn=waldt(c,tol); res[tol].append(p)
    conds.append(cn)
  print(n,r,f"cens={np.mean(cens):.2f}",{t:round(float(np.mean(np.array(v)<0.05)),3) for t,v in res.items()}, "medcond",np.median(conds))
