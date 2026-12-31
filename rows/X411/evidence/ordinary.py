"""Labels of TMLE in 16 plain setups. Run: python ordinary.py 2>/dev/null"""
import warnings; warnings.filterwarnings("ignore")
import numpy as np, sys
from joblib import Parallel, delayed
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.estimators import TMLE
import pandas as pd
def data(n,seed=1,binary=True,k=2,cl=None):
    r=np.random.default_rng(seed); W=r.normal(size=(n,3)); 
    p=1/(1+np.exp(-.4*W[:,0]))
    A=(r.uniform(size=n)<p).astype(int) if k==2 else r.integers(0,k,n)
    lp=-.3+.5*A+.4*W[:,1]
    Y=(r.uniform(size=n)<1/(1+np.exp(-lp))).astype(float) if binary else lp+r.normal(size=n)
    d=pd.DataFrame(W,columns=list("xyz")); d["A"]=A; d["Y"]=Y
    if cl: d["id"]=r.integers(0,cl,n)
    return d
L=dict(outcome_learner=None,treatment_learner=None)
def go(name,dk,ek,fk={}):
    try:
        d=data(**dk); b=dk.get("binary",True)
        est=TMLE(**({"outcome_learner":LogisticRegression(C=np.inf) if b else LinearRegression(),"treatment_learner":LogisticRegression(C=np.inf),"random_state":1}|ek))
        kw=dict(fk)
        if "id" in d: kw["id"]="id"
        res=est.fit(d,outcome="Y",treatment="A",covariates=["x","y","z"],**kw)
        out=[f"### {name}"]
        for k,e in (res.estimates if hasattr(res,'estimates') else {n:v for r in res.values() for n,v in r.estimates.items()}).items():
            out.append(f"  {k:14s} {e.support.label:12s} {e.support.row} :: {'' if e.support.label=='supported' else e.support.reason[:260]}")
        return "\n".join(out)
    except Exception as x: return f"### {name}\n  ERR {type(x).__name__}: {str(x)[:300]}"
E5={"estimands":("ate","rr","or","att","ey0","ey1")}
jobs=[("binary default folds",dict(n=1000),{}),
("binary all estimands",dict(n=1000),{"estimands":("ate","rr","or","att","atc","ey")}),
("binary 5 folds",dict(n=1000),{"n_folds":5}),
("binary 20 folds",dict(n=1000),{"n_folds":20}),
("continuous no bounds, in sample",dict(n=1000,binary=False),{"cross_fit":False}),
("continuous bounds cross-fit",dict(n=1000,binary=False),{"q_bounds":(-10,10)}),
("continuous bounds in-sample",dict(n=1000,binary=False),{"cross_fit":False,"q_bounds":(-10,10)}),
("3 arms",dict(n=1500,k=3),{}),("4 arms",dict(n=2000,k=4),{}),
("60 clusters",dict(n=1200,cl=60),{}),("200 clusters",dict(n=2000,cl=200),{}),("30 clusters",dict(n=1200,cl=30),{}),
("repeats 5",dict(n=800),{"repeats":5}),("g_bounds .025",dict(n=1000),{"g_bounds":(0.025,.975)}),
("in-sample binary",dict(n=1000),{"cross_fit":False}),("n=200 in-sample",dict(n=200),{"cross_fit":False}),
]
print("\n".join(Parallel(n_jobs=4)(delayed(go)(*j) for j in jobs)))
