import numpy as np
from scipy.stats import chi2
rng=np.random.default_rng(1)
def stat(s,delta,B=10):
    n=len(s); s=np.maximum(s,1e-5)
    j=np.ceil(B*s).astype(int); j=np.clip(j,1,B)   # bucket index, 1 = lowest survival prob
    b=np.zeros(B)
    ev=delta==1
    np.add.at(b,j[ev]-1,1.0)
    for sj,jj in zip(s[~ev],j[~ev]):
        b[:jj-1]+=1/(B*sj)
        b[jj-1]+=1-(jj-1)/(B*sj)
    return (B/n)*np.sum((b-n/B)**2)
def run(n,cens_rate,reps=2000,x_dep=True):
    rej=0; pm=[]
    for _ in range(reps):
        x=rng.normal(size=n)
        lam=np.exp(0.5*x)
        d=rng.exponential(1/lam)
        c=rng.exponential(1/(cens_rate*np.exp(0.5*x*(1 if x_dep else 0))))
        t=np.minimum(d,c); delta=(d<=c).astype(int)
        s=np.exp(-lam*t)       # true S(t|x) at observed time
        p=chi2.sf(stat(s,delta),9); rej+= p<0.05; pm.append(p)
    return rej/reps, np.mean(delta==0)
for rate in [0.0,0.2,0.5,1.0,3.0,10.0]:
    for n in [200,1000]:
        if rate==0.0:
            rej=0
            for _ in range(2000):
                x=rng.normal(size=n); lam=np.exp(0.5*x); d=rng.exponential(1/lam)
                rej+= chi2.sf(stat(np.exp(-lam*d),np.ones(n,int)),9)<0.05
            print(rate,n,'uncens',rej/2000)
        else:
            r,cf=run(n,rate)
            print(rate,n,'censfrac~%.2f'%cf,'false alarm',r)
