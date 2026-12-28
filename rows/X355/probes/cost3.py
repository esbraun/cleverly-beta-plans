"""Every history possible, no fits. R = U * sigma / SE with SE = sigma*sqrt(mean w^2/n), w the policy weight at the true treatment and censoring chances."""
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
ex=lambda x:1/(1+np.exp(-x))
def sim(a):
    T,n,gl,ql,s=a; r=np.random.default_rng(s); w=r.normal(size=n); al=np.ones(n,bool); code=np.zeros(n,int); prev=np.zeros(n); sh=np.ones(1); S=np.ones(1); U=0.; W=np.ones(n)
    for k in range(T):
        g=ex(gl[0]+gl[1]*w+gl[2]*(prev-.5)); a_=(r.random(n)<g).astype(int); K=2**k
        q=ql[0]+ql[1]*prev if k else np.full(n,ql[0]); 
        pr=np.arange(K)%2 if k else np.zeros(1); q1=ql[0]+ql[1]*pr; s2=np.column_stack([sh*(1-q1),sh*q1]).ravel(); S2=np.repeat(S,2)
        new=code*2+a_; stay=al&(r.random(n)>.03); y=r.random(n)<.05
        W=np.where(al,W*np.where(a_==1,q/g,(1-q)/(1-g))*np.where(stay,1/.97,0),W)
        F=np.bincount(new[stay],minlength=2*K); E=np.bincount(new[stay&y],minlength=2*K)
        U+=(s2*S2)[F==0].sum(); S=np.where(F==0,0,S2*(1-E/np.maximum(F,1))); sh=s2; al=stay&~y; code=new; prev=a_.astype(float)
    return T,n,str(gl),str(ql),U*np.sqrt(n),U*np.sqrt(n)/np.sqrt(np.mean(W**2))
if __name__=="__main__":
    J=[(T,n,g,q,s) for T in (2,3,4,5,6,10) for n in (200,1000,4000,16000) for g in ((0,.5,0),(-1,.5,2),(-1.5,1,3)) for q in ((.5,0),(.2,.6),(.9,0)) for s in range(150)]
    with ProcessPoolExecutor(3) as e: R=pd.DataFrame(list(e.map(sim,J,chunksize=100)),columns="T n g q d R".split())
    for c in (.25,.5,1.): R[f"c{c}"]=R.R>=c
    A=R.groupby(["T","g","n","q"])[["c0.25","c0.5","c1.0"]].mean(); B=A.groupby(level=[0,1,2]); print(B.mean().round(2).join(B.max().round(2),rsuffix=" max").to_string())
