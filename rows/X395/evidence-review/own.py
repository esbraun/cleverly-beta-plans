"""Reviewer's inputs that the plan does not name. python own.py N workers names.  seeds [3950043, law, i]"""
import os,sys,time
os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1")
import warnings; warnings.simplefilter("ignore")
from pathlib import Path
from multiprocessing import Pool
import numpy as np,pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
K=["arms3","conf","miss","wts"]
def one(job):
    k,i=job; r=np.random.default_rng([3950043,K.index(k),i]); n=8000
    W=r.binomial(1,.5,n); lr=lambda:LogisticRegression(C=1e6,max_iter=500); kw={}; f={}
    top,bot="1","0"
    if k=="arms3":
        A=r.choice(3,size=n,p=[.98,.01,.01]); P=np.array([.99,.98,.93]); Y=r.binomial(1,P[A]); T=P[2]/P[1]; top,bot="2","1"
    elif k=="conf":
        g=np.where(W==1,.02,.008); A=r.binomial(1,g); q1=np.where(W==1,.92,.97); q0=np.where(W==1,.985,.995)
        Y=r.binomial(1,np.where(A==1,q1,q0)); T=q1_m/q0_m if 0 else (.92+.97)/(.985+.995)
    else:
        A=r.binomial(1,.015,n); Y=r.binomial(1,np.where(A==1,.94,.99)); T=.94/.99
    d=pd.DataFrame(dict(Y=Y.astype(float),A=A,W=W))
    if k=="miss":
        d["R"]=1-(r.random(n)<np.where(W==1,.1,.3)).astype(int); d.loc[d.R==0,"Y"]=np.nan; kw["missingness_learner"]=lr(); f["delta"]="R"

    if k=="wts": d["w"]=r.choice([.5,1.,2.],n); f["weights"]="w"
    b=dict(k=k,i=i,truth=T,x1=0,x0=0,m=0)
    try:
        res=TMLE(outcome_learner=lr(),treatment_learner=lr(),n_folds=5,simultaneous=False,random_state=i,estimands=("rr","ey"),**kw).fit(d,outcome="Y",treatment="A",covariates=["W"],**f)
        s=res.single();E=s.estimates; m={q:v for q,v in E.items() if q.startswith("ey")}
        M={t:next(v for q,v in m.items() if q in(f"ey[{t}]",f"ey[{t}.0]",f"ey{t}")) for t in(top,bot)}
        e=s.ratio(M[top].name,M[bot].name,kind="rr")
        lo,hi=e.plugin_interval;c1,c0=(np.asarray(M[t].influence_curve)/M[t].psi for t in(top,bot))
        b.update(lab=e.support.label,shown=int(e.supplies_inference),psi=e.psi,lo=lo,hi=hi,se=e.plugin_std_error,acc=e.acceleration,df=e.small_sample_df,ref=e.effective_df,mar=e.residual_margin,v1=c1.var()/n,v0=c0.var()/n,v=(c1-c0).var()/n)
    except Exception as x:
        if i==0: print(k,repr(x)[:600], flush=True)
        b.update(lab=type(x).__name__,shown=0)
    return b
if __name__=="__main__":
    N,w=map(int,sys.argv[1:3])
    with Pool(w) as p:
        for k in sys.argv[3:]:
            d=pd.DataFrame(p.map(one,[(k,i) for i in range(N)],chunksize=5)); d["cpu"]=0
            d.reindex(columns="k i truth x1 x0 m lab shown psi lo hi se acc df ref mar v1 v0 v cpu".split()).to_csv(f"own_{k}.csv",index=False); print(k,d.lab.value_counts().to_dict(),flush=True)
