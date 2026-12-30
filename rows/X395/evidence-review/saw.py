# exact: fixed m treated of n, no covariate, leverage-free log Wald; coverage given both arms have a non-event
import numpy as np
from scipy.stats import binom,norm,t
def cov(m,N,p1,p0,infl=1.0):
    x=np.arange(1,m); y=np.arange(1,N)
    px=binom.pmf(x,m,1-p1); yk=binom.pmf(y,N,1-p0); k=yk>1e-12; y=y[k]; yk=yk[k]
    a=1-x/m; b=1-y/N
    e=np.log(a)[:,None]-np.log(b); s=np.sqrt((x/m/a/m)[:,None]*infl+(y/N/b/N))
    T=np.log(p1/p0); c=abs(e-T)<=1.96*s
    w=px[:,None]*yk
    return (w*c).sum()/w.sum(), (w*c).sum(), px[0]/px.sum()
print("m=50, N=3950, p0=.99: p1, exp nonevents, cov|shown, cov all, P(x=1|shown)")
r=[]
for p1 in np.arange(.900,.9801,.004):
    c=cov(50,3950,p1,.99,50/49); r.append(c[0]); print(round(p1,3),round(50*(1-p1),2),*(round(v,4) for v in c))
print("mean over grid",np.mean(r),"min",min(r))
