"""Repair A under strain, seed 409000: static hazard plan, full samples; survival chance sits only in the heavy rows, or in few clusters. r_static3.py case"""
import sys,fix
from routes import *
case=sys.argv[1]; hits=kept=0; R=60; w_=[]
for i in range(R):
    g=np.random.default_rng([409000,["heavy","cluster","visits"].index(case),i]); n=600; w=np.repeat([0,1],n//2); K=3 if case=="visits" else 2
    wt=np.where(g.random(n)<.1,8.,1.); cl=np.arange(n)%40
    while True:
        a=g.integers(0,2,n); al=np.ones(n,bool); D={"W":w,"A":a}; P=g.random(n)<.5
        s=np.where(wt>1,.15,0) if case=="heavy" else (np.full(n,3/75) if case=="visits" else (g.random(40)<.05)[cl]*1.)
        surv=1.
        for k in range(K):
            h=np.where(a==1,(1-s) if k==K-1 else .5,.15); e=al&(g.random(n)<h); al&=~e
            D[f"P{k+1}"]=(~al&P).astype(int); D[f"Q{k+1}"]=(~al&~P).astype(int); D[f"E{k+1}"]=(~al).astype(int)
        if not al[a==1].any(): break
    m={"heavy":(.1*8*.15)/(.1*8+.9),"cluster":.05,"visits":3/75}[case]; t=1-m*.5**(K-1)
    d=pd.DataFrame(D).assign(wt=wt if case=="heavy" else 1.,cl=cl)
    kw=dict(weights="wt") if case=="heavy" else dict(id="cl") if case=="cluster" else {}
    r=seeded(d,"hazard",regimens=one,**kw); e=total(r,k=K); kept+=e.supplies_inference
    with proto.setting("off"): lo,hi=(e.ci if e.supplies_inference else (np.nan,np.nan))
    hits+=lo<=t<=hi; w_.append(lo)
print(case,"kept",kept,"covers",hits,"of",R,"truth ~%.4f lower limit median %.4f"%(t,np.nanmedian(w_)))
