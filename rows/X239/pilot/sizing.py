import numpy as np, pandas as pd
from scipy.stats import beta
d=pd.read_csv("/tmp/x239/pilot2_4000.csv"); B=2400; rng=np.random.default_rng(1)
d["rep"]=d.groupby(["law","name"]).cumcount()
def ci(k,n): return beta.ppf(.005,k,n-k+1),beta.ppf(.995,k+1,n-k)
def run(R,center,S=400):
    ok=np.ones(S,bool); worst={}
    for law,g in d.groupby("law"):
        E=g.pivot(index="rep",columns="name",values="err").to_numpy(); Se=g.pivot(index="rep",columns="name",values="se").to_numpy(); C=g.pivot(index="rep",columns="name",values="cov").to_numpy().astype(float)
        nm=sorted(g.name.unique())
        E=E-E.mean(0)
        if center: Se=Se*(E.std(0,ddof=1)/Se.mean(0)); C=(np.abs(E)<=1.96*Se).astype(float)
        m4=(E**4).mean(0)/(E**2).mean(0)**2
        for s in range(S):
            i=rng.integers(0,B,R); r=Se[i].mean(0)/E[i].std(0,ddof=1); h=2.576*r*np.sqrt((m4-1)/(4*R))
            k=C[i].sum(0); lo,hi=ci(k,R)
            p=(r-h>=.93)&(r+h<=1.07)&(lo>=.92)&(hi<=.98)
            ok[s]&=p.all()
            for n,q in zip(nm,p): worst[(law[:5],n)]=worst.get((law[:5],n),0)+q/S
    w=sorted(worst.items(),key=lambda t:t[1])[:3]
    return ok.mean(),w
for R in (2400,4000,6000,8000):
    for c in (True,False): print(R,"calibrated" if c else "pilot plug-in",*run(R,c))
