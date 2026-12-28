"""LTMLE fits of laws of nodes_search.py. Treatment model: a constant per node. Outcome model: saturated in the treatments, with a noise covariate.
Arguments: fits, "K,law,seed,kind" ..."""
from pathlib import Path
import sys,warnings;warnings.filterwarnings("ignore");H_=Path(__file__).resolve().parent;sys.path[:0]=[str(H_),str(H_.parent/"evidence")]
import numpy as np,pandas as pd
from dataclasses import replace
from multiprocessing import get_context
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LinearRegression,LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
from cleverly.longitudinal import LTMLE,DynamicRegimen
from cleverly.interventions import Stochastic
from nodes_search import law,parts,setup
def one(a):
    key,i=a;K,s,seed,kind=key.split(",");K=int(K);n,g,p1,p0,q=law(K,int(s),int(seed),kind);_,P,_,prod=setup(g,p1,p0);rng=np.random.default_rng([99,K,int(s),i])
    A=rng.binomial(1,g,(n,K));ix=(A*2**np.arange(K)[::-1]).sum(1);Y=rng.binomial(1,q[ix]).astype(float);tr=float(((prod(p1,0,K)-prod(p0,0,K))*q).sum())
    f=pd.DataFrame({"W":rng.normal(size=n),**{f"A{k}":A[:,k] for k in range(K)},"Y":Y})
    st=lambda p,nm:DynamicRegimen(nm,tuple(Stochastic(lambda h,u=u:np.tile([1-u,u],(len(h),1)),f"{nm}{k}",density_kind="known") for k,u in enumerate(p)),rule_kind="known")
    f0=f;tv={f"L{k}":rng.normal(size=n) for k in range(1,K)};f=f.assign(**tv)
    poly=lambda m:make_pipeline(PolynomialFeatures(K,interaction_only=True),m)
    try:r=LTMLE({"one":st(p1,"one"),"zero":st(p0,"zero")},reference="zero",n_folds=1,simultaneous=False,random_state=0,outcome_learner=poly(LogisticRegression(C=1e6,max_iter=500)),pseudo_learner=poly(LinearRegression()),treatment_learner=DummyClassifier()).fit(f,outcome="Y",treatment=tuple(f"A{k}" for k in range(K)),baseline=("W",),time_varying=((),*[(f"L{k}",) for k in range(1,K)]))
    except Exception as x: return key,"fail:"+type(x).__name__+str(x)[:200],*[np.nan]*6
    e=[v for k,v in r.estimates.items() if k.startswith("ate")][0]
    if "[zero" in e.name and "- " not in e.name and e.name.index("zero")<e.name.find("one"): tr=-tr
    if e.components is None or not e.supplies_inference: return key,"other:"+str(e.inference),*[np.nan]*6
    N=np.bincount(ix,minlength=2**K)[None].astype(float);E=np.bincount(ix,Y,2**K)[None];ad=[float(x[0]) for x in parts(n,A.mean(0),p1,p0,N,E)]
    b=replace(e,components=None,skew_interval=True);c=lambda z:float(z.ci[0]<=tr<=z.ci[1])
    return key,e.support.label+" "+e.name,c(e),c(b),*[c(replace(b,variance=e.variance+x)) for x in ad],e.psi-tr
if __name__=="__main__":
    with get_context("spawn").Pool(4) as p:D=pd.DataFrame(p.map(one,[(k,i) for k in sys.argv[2:] for i in range(int(sys.argv[1]))],chunksize=5),columns="key label mover none plan credit nodes err".split())
    for k,g in D.groupby("key"): print(k,len(g),g.label.value_counts().to_dict(),g.iloc[:,2:].mean().round(4).to_dict())
