"""Coverage of the ATE interval in five plain setups. Run from any folder: python coverage.py 2000"""
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, sys, time
from joblib import Parallel, delayed
from scipy.special import expit
from sklearn.linear_model import LogisticRegression, LinearRegression
from cleverly.estimators import TMLE
def draw(cfg,s):
    r=np.random.default_rng([sum(map(ord,cfg)),s]); n=1000
    W=r.normal(size=(n,3)); k=3 if cfg=="arms3" else 2; c=None; u=0
    if cfg.startswith("cl"):
        J=int(cfg[2:]); c=r.integers(0,J,n); u=(r.normal(size=J)*.5)[c]
    if k==3: A=(r.uniform(size=n)[:,None]>np.cumsum(np.exp(np.c_[0*W[:,0],.4*W[:,0],-.3*W[:,1]])/np.exp(np.c_[0*W[:,0],.4*W[:,0],-.3*W[:,1]]).sum(1,keepdims=True),1)).sum(1).clip(0,2)
    else: A=(r.uniform(size=n)<expit(.4*W[:,0])).astype(int)
    f=lambda a:-.3+.5*(a==1)+.2*(a==2)+.4*W[:,1]+.3*W[:,0]+u
    cont=cfg=="cont"
    Y=f(A)+r.normal(size=n) if cont else (r.uniform(size=n)<expit(f(A))).astype(float)
    d=pd.DataFrame(W,columns=list("xyz")); d["A"]=A; d["Y"]=Y; kw={}
    if c is not None: d["id"]=c; kw["id"]="id"
    g=LinearRegression() if cont else LogisticRegression(C=np.inf)
    o=dict(cross_fit=False) if cont else (dict(repeats=3) if cfg=="rep" else {})
    e=TMLE(outcome_learner=g,treatment_learner=LogisticRegression(C=np.inf),random_state=s,**o).fit(d,outcome="Y",treatment="A",covariates=["x","y","z"],**kw).single()["ate[1.0 vs 0.0]" if k==3 else "ate"]
    return e.ci[0],e.ci[1],e.support.label
def truth(cfg):
    if cfg=="cont": return .5
    r=np.random.default_rng(0); m=2_000_000; l=-.3+.5*r.normal(size=m)+(.5*r.normal(size=m) if cfg.startswith("cl") else 0)
    return (expit(l+.5)-expit(l)).mean()
R=int(sys.argv[1])
for cfg in ("arms3","cl60","cl200","rep","cont"):
    t=time.time(); T=truth(cfg); o=Parallel(n_jobs=4,backend="multiprocessing")(delayed(draw)(cfg,s) for s in range(R))
    a=np.array([(x[0]<=T<=x[1]) for x in o]); print(cfg,R,"cover",round(a.mean(),4),"mcse",round((a.mean()*(1-a.mean())/R)**.5,4),{l:sum(x[2]==l for x in o) for l in {x[2] for x in o}},round(time.time()-t,1),"s",flush=True)
