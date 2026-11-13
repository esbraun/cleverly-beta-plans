import numpy as np
from scipy import stats
def cp(k,n,a=0.01):
    lo = stats.beta.ppf(a/2,k,n-k+1) if k>0 else 0.0
    hi = stats.beta.ppf(1-a/2,k+1,n-k) if k<n else 1.0
    return lo,hi
def pband(c,R,lo=0.92,hi=0.98):
    k=np.arange(R+1); pm=stats.binom.pmf(k,R,c)
    ok=np.array([ (cp(x,R)[0]>=lo and cp(x,R)[1]<=hi) for x in k])
    return pm[ok].sum()
def pupper_below(c,R,thr):
    k=np.arange(R+1); pm=stats.binom.pmf(k,R,c)
    return pm[np.array([cp(x,R)[1]<thr for x in k])].sum()
def plower_below(c,R,thr):
    k=np.arange(R+1); pm=stats.binom.pmf(k,R,c)
    return pm[np.array([cp(x,R)[0]<thr for x in k])].sum()
for R in (1200,1600,2000):
    print(R, [round(pband(c,R),4) for c in (0.94,0.945,0.95,0.955,0.96)])
print('family 11 cells at .95, R=1600:', pband(.95,1600)**11)
print('normal control fails band (lower<0.92) at c=.9247 R=1600', plower_below(.9247,1600,.92), 'R=2000', plower_below(.9247,2000,.92))
print('masking control upper<0.90 at c=.80, R=1000', pupper_below(.80,1000,.90))
