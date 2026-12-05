import numpy as np
from scipy.stats import norm, beta, binom
for m in (2,3,4,6): print("m",m,"z",round(norm.ppf(1-0.05/(2*m)),4))
def ub(k,R,c=0.99): return np.where(k==R,1.0,beta.ppf(c,k+1,R-k))
def lb(k,R,c=0.99): return np.where(k==0,0.0,beta.ppf(1-c,k,R-k+1))
def pu(R,ceil,p):
    k=np.arange(R+1); return binom.pmf(k,R,p)[ub(k,R)<=ceil].sum()
def pl(R,fl,p,strict=False):
    k=np.arange(R+1); L=lb(k,R); ok=(L>fl) if strict else (L>=fl); return binom.pmf(k,R,p)[ok].sum()
print("S1 3200 .075:",[(p,round(pu(3200,.075,p),4)) for p in (.05,.055,.06,.065)])
print("S2 3200 .05:",[(p,round(pu(3200,.05,p),4)) for p in (.025,.03,.035)])
print("F1 2000 .05:",[(p,round(pu(2000,.05,p),4)) for p in (.01,.03,.035)])
print("D1 1000 .8:",[(p,round(pl(1000,.8,p),4)) for p in (.85,.88,.9)])
print("M1 2000 .8:",[(p,round(pl(2000,.8,p),4)) for p in (.85,.9,1.0)])
print("S3c 3200 >.075:",[(p,round(pl(3200,.075,p,True),4)) for p in (.10,.12,.15)])
print("B2 3200 .075:",[(p,round(pu(3200,.075,p),4)) for p in (.05,.0625)])
print("B3 1000 .8:",[(p,round(pl(1000,.8,p),4)) for p in (.88,.85)])
# product nominal: S1,S2,S3,S4,S3c,F1,M1,D1,B1,B2,B3
nom=pu(3200,.075,.05)**3*pu(3200,.05,.025)*pu(2000,.05,.01)*pl(1000,.8,.88)*pl(1000,.8,.88)*pu(3200,.075,.05)*0.95
print("product nominal (B1=.95, B2 at .05):",round(nom,4))
alt=pu(3200,.075,.055)**3*pu(3200,.05,.025)*pu(2000,.05,.01)*pl(1000,.8,.88)**2*pu(3200,.075,.05)*0.95
print("product S1,S3,S4 at .055:",round(alt,4))
print("at R=2400 S1 .055",round(pu(2400,.075,.055),4))
# B2: two intervals at bonferroni over rows in the call: how many rows? W1,W2 -> m=2 rows, family .05
