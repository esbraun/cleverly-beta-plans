import numpy as np
from scipy import stats
exec(open('rows/X131/wald_pilot.py').read().split('rng=np.random.default_rng(1)')[0])
rng=np.random.default_rng(5)
for n in (1000,4000):
 for r in (0.5,2.0,4.0):
  ps=[];mins=[]
  for _ in range(500):
    x=rng.normal(size=n); T=rng.exponential(1/np.exp(0.5*x)); C=rng.exponential(1/(r*np.exp(0.5*x)))
    t=np.minimum(T,C); d=(T<=C)
    S=np.exp(-np.exp(0.5*x)*t); c=contrib(np.where(d,S,0.0),S)
    ps.append(wald(c)); mins.append(np.bincount(np.minimum((S[d]*B).astype(int),B-1),minlength=B).min())
  ps=np.array(ps);mins=np.array(mins)
  print(n,r,"medmin",np.median(mins),{m:(round(float(np.mean(ps[mins>=m]<0.05)),3),round(float(np.mean(mins>=m)),2)) for m in (0,5,10,20,40)})
