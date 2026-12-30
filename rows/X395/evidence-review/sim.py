"""Fresh draws for the review of X395. python sim.py N workers name...  seeds [3950042, law index, i]."""
import os,sys,time
os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1")
import warnings; warnings.simplefilter("ignore")
from pathlib import Path
from multiprocessing import Pool
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.dummy import DummyClassifier
from cleverly.estimators import TMLE
# n, treated share, risk control, risk treated, folds, fixed count
L=dict(
 F15=(4000,.0125,.99,.936,15,1),F10=(4000,.0125,.99,.936,10,1),F5=(4000,.0125,.99,.936,5,1),
 F15a=(4000,.0125,.99,.932,15,1),F15b=(4000,.0125,.99,.940,15,1),F15c=(4000,.0125,.99,.948,15,1),F15d=(4000,.0125,.99,.904,15,1),
 B15=(4000,.0125,.99,.936,15,0),B5=(8000,.0125,.99,.95,5,0),
 T500=(500,.10,.99,.936,5,1),T1000=(1000,.05,.99,.936,5,1),T1000f=(1000,.05,.99,.936,10,1),T300=(300,1/6,.98,.936,5,1),T200=(200,.5,.97,.92,5,1),
 T2000=(2000,.025,.99,.936,10,1),
 low=(1000,.1,.10,.05,5,0),low5=(2000,.05,.05,.10,5,0),mid=(1000,.1,.5,.7,5,0),up=(1000,.1,.7,.8,5,0),edge=(500,.05,.8,.8,5,0),bal=(1000,.5,.3,.5,5,0),half=(500,.05,.7,.7,5,0),
 rev=(4000,.98,.935,.99,5,0),
 M25=(500,.05,.98,.6,5,1),M25b=(500,.05,.95,.6,5,0),
)
K=list(L)
def one(job):
    k,i=job; n,g,b,a,f,fx=L[k]
    r=np.random.default_rng([3950042,K.index(k),i])
    W=r.binomial(1,.5,n); A=r.permutation((np.arange(n)<round(n*g)).astype(int)) if fx else r.binomial(1,g,n)
    Y=r.binomial(1,np.where(A==1,a,b))
    lr=lambda:LogisticRegression(C=1e6,max_iter=500)
    t=time.process_time()
    base=dict(k=k,i=i,truth=a/b,x1=int(A@(1-Y)),x0=int((1-A)@(1-Y)),m=int(A.sum()))
    try:
        res=TMLE(outcome_learner=lr(),treatment_learner=DummyClassifier(strategy="prior") if fx else lr(),n_folds=f,simultaneous=False,random_state=i,estimands=("rr","ey1","ey0")).fit(pd.DataFrame(dict(Y=Y,A=A,W=W)),outcome="Y",treatment="A",covariates=["W"])
        E=res.single().estimates; e=next(v for q,v in E.items() if q.startswith("rr"))
        lo,hi=e.plugin_interval; m1,m0=E["ey1"],E["ey0"]
        c1,c0=(np.asarray(m.influence_curve)/m.psi for m in (m1,m0))
        base.update(lab=e.support.label,shown=int(e.supplies_inference),psi=e.psi,lo=lo,hi=hi,se=e.plugin_std_error,acc=e.acceleration,df=e.small_sample_df,ref=e.effective_df,mar=e.residual_margin,v1=c1.var()/n,v0=c0.var()/n,v=(c1-c0).var()/n)
    except Exception as x: base.update(lab=type(x).__name__,shown=0)
    base["cpu"]=time.process_time()-t
    return base
if __name__=="__main__":
    N=int(sys.argv[1]); w=int(sys.argv[2])
    with Pool(w) as p:
        for k in sys.argv[3:]:
            f=Path(k+".csv"); s=len(pd.read_csv(f)) if f.exists() else 0
            for j in range(s,N,500):
                d=pd.DataFrame(p.map(one,[(k,i) for i in range(j,min(N,j+500))],chunksize=10))
                d=d.reindex(columns="k i truth x1 x0 m lab shown psi lo hi se acc df ref mar v1 v0 v cpu".split())
                d.to_csv(f,mode="a",header=not f.exists(),index=False)
            print(k,flush=True)
