"""Positivity holds: how often the largest demand of an unseen history reaches N0. No fits."""
import sys, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
ex=lambda x:1/(1+np.exp(-x))
def sim(a):
    T,n,gl,ql,s=a; r=np.random.default_rng(s); w=r.normal(size=n); alive=np.ones(n,bool); code=np.zeros(n,int); fol=np.ones(n,bool); mx=[0.]*3; q_=None
    # path demand: every row at risk splits its mass over histories; policy constant in W within q-setting, so mass depends on the code only
    mass=np.ones(1)
    out=0.; outp=0.; outf=0.
    foldid=r.integers(0,5,n); prev=np.zeros(n)
    for k in range(T):
        g=ex(gl[0]+gl[1]*w+gl[2]*(prev-.5)); a_=(r.random(n)<g).astype(int)
        qv=lambda pr:np.clip(ql[0]+ql[1]*pr,0,1)
        q1=qv(prev)
        K=2**k; risk=alive
        D1=np.bincount(code[risk],weights=q1[risk],minlength=K); D0=np.bincount(code[risk],weights=1-q1[risk],minlength=K)
        D=np.column_stack([D0,D1]).ravel(); new=code*2+a_; stay=risk&(r.random(n)>.03)
        F=np.bincount(new[stay],minlength=2*K)
        pr=np.arange(K)%2 if k else np.zeros(1); mass=np.column_stack([mass*(1-qv(pr)),mass*qv(pr)]).ravel()
        Dp=mass*risk.sum(); un=F==0
        out=max(out,D[un].max(initial=0)); outp=max(outp,Dp[un].max(initial=0))
        for f in range(5):
            uf=np.bincount(new[stay&(foldid!=f)],minlength=2*K)==0; Df=np.column_stack([np.bincount(code[risk&(foldid!=f)],weights=(1-q1)[risk&(foldid!=f)],minlength=K),np.bincount(code[risk&(foldid!=f)],weights=q1[risk&(foldid!=f)],minlength=K)]).ravel(); outf=max(outf,Df[uf].max(initial=0))
        y=r.random(n)<.05; alive=stay&~y; code=new; prev=a_.astype(float)
    return T,n,str(gl),str(ql),out,outp,outf
if __name__=="__main__":
    J=[(T,n,g,q,s) for T in (2,3,4,6,10) for n in (200,1000,4000) for g in ((0,.5,0),(-1,.5,2),(-1.5,1,3)) for q in ((.5,0),(.2,.6),(.9,0)) for s in range(300)]
    with ProcessPoolExecutor(4) as e: R=pd.DataFrame(list(e.map(sim,J,chunksize=200)),columns="T n g q obs path fold".split())
    R["any"]=R[["obs","path"]].max(axis=1)
    for N0 in (3,5,10,20,30): 
        for c in ("obs","path","fold"): R[f"{c}{N0}"]=R[c]>=N0
    pd.set_option("display.width",250); pd.set_option("display.max_rows",200)
    print(R.groupby(["T","n","g"])[[f"{c}{k}" for c in ("obs","fold") for k in (5,10,20,30)]].mean().round(3).to_string())
