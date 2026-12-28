"""Coverage of the limits of the dose bound: one fitted model, two counts (X344 check, finding 3).
python change_coverage.py ROWS ATOMS DEGREE DRAWS ; DEGREE 1, 2, 22 (exact two), 33 (exact three)"""
import os,sys,time,warnings
warnings.filterwarnings("ignore")
from multiprocessing import Pool
import numpy as np,pandas as pd
from sklearn.linear_model import LogisticRegression as L
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures as PF
from cleverly.estimators import TMLE
from cleverly.interventions import Shift
from cleverly.sensitivity.omitted_variable import omitted_variable_bounds
N,K,DEG,DRAWS=map(int,sys.argv[1:5])
D=np.linspace(0,3,K); step=round(1/(D[1]-D[0])); T=np.array([i+step if D[i]+1<=3+1e-9 else i for i in range(K)])
SL=np.array([.3,-.2]); BW=np.array([.3,.2])
def G(W):
    e=(D-1.5)[None]*(W@SL)[:,None]*.5; e=np.exp(e-e.max(1,keepdims=True)); return e/e.sum(1,keepdims=True)
def Q(W): return 1/(1+np.exp(.6-.4*D[None]-(W@BW)[:,None]))
def truth():
    r=np.random.default_rng(1); W=r.normal(size=(400000,2)); g,q=G(W),Q(W)
    ind=np.zeros_like(g)
    for a,t in enumerate(T): ind[:,t]+=g[:,a]
    return (g*q[:,T]).sum(1).mean(),(g*q*(1-q)).sum(1).mean(),(ind**2/g).sum(1).mean()
PSI,S2,NU2=truth()
def lr(d):
    m=L(C=1e8,max_iter=3000,solver="newton-cholesky")
    if d==1: return m
    return make_pipeline(PF({2:(1,2),3:(1,3),22:(2,2),33:(3,3)}[d],interaction_only=True,include_bias=False),m)
def one(s):
    r=np.random.default_rng([344,s,N,K]); W=r.normal(size=(N,2)); a=(G(W).cumsum(1)<r.uniform(size=N)[:,None]).sum(1).clip(0,K-1)
    y=(r.uniform(size=N)<Q(W)[np.arange(N),a]).astype(float)
    f=pd.DataFrame(W,columns=["W0","W1"]).assign(A=D[a],Y=y)
    try:
        res=TMLE(outcome_learner=lr(DEG),treatment_learner=lr(1),cross_fit=False,simultaneous=False,g_bounds=(.01,.99),random_state=0,density_bins=K,
          policies=[Shift(0.,cap=3.,name="natural course"),Shift(1.,cap=3.,name="+1")]).fit(f,outcome="Y",treatment="A",covariates=["W0","W1"],dose_atoms=tuple(D)).single()
        b=omitted_variable_bounds(res,"ey_policy[+1]",cf_y=.3,cf_d=.2,level=.95)
    except Exception as e: return dict(err=type(e).__name__)
    h=np.sqrt(.3*.2/.8*S2*NU2)
    return dict(err="",count=res.config.fitted_columns,lic=b.limit_reading.licensed,lo=b.ci_lower<=PSI-h,hi=b.ci_upper>=PSI+h,both=(b.ci_lower<=PSI-h)&(b.ci_upper>=PSI+h))
if __name__=="__main__":
    t=time.time()
    with Pool(4) as p: o=pd.DataFrame(p.map(one,range(DRAWS),chunksize=5))
    k=o[o.err==""]
    print(f"n={N} atoms={K} degree={DEG} fits={len(k)} errors={len(o)-len(k)} count={k['count'].max()} licensed={k.lic.mean():.3f}",
      *(f"{c}={k[c].astype(float).mean():.4f}({k[c].astype(float).std()/len(k)**.5:.4f})" for c in ("lo","hi","both")),f"{time.time()-t:.0f}s",flush=True)
