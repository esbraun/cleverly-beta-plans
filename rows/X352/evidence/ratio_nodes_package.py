"""LTMLE fits of the ratio of two stochastic policies that differ at both nodes, at laws of ratio_nodes_search.py. Treatment model: a constant per node.
Outcome model: saturated in the treatments, with noise covariates. Arguments: fits, "K,law,seed,kind" ..."""
import sys,warnings;warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from dataclasses import replace
from multiprocessing import get_context
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LinearRegression,LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
from cleverly.longitudinal import LTMLE,DynamicRegimen
from cleverly.interventions import Stochastic
from ratio_nodes_search import law,parts,setup
def one(a):
    key,i=a;K,s,seed,kind=key.split(",");K=int(K);n,g,p1,p0,q=law(K,int(s),int(seed),kind);_,P,_,prod=setup(g,p1,p0);rng=np.random.default_rng([3526,K,int(s),i])
    A=rng.binomial(1,g,(n,K));ix=(A*2**np.arange(K)[::-1]).sum(1);Y=rng.binomial(1,q[ix]).astype(float);tr=np.log((prod(p1,0,K)*q).sum()/(prod(p0,0,K)*q).sum())
    f=pd.DataFrame({"W":rng.normal(size=n),**{f"A{k}":A[:,k] for k in range(K)},**{f"L{k}":rng.normal(size=n) for k in range(1,K)},"Y":Y})
    st=lambda p,nm:DynamicRegimen(nm,tuple(Stochastic(lambda h,u=u:np.tile([1-u,u],(len(h),1)),f"{nm}{k}",density_kind="known") for k,u in enumerate(p)),rule_kind="known")
    poly=lambda m:make_pipeline(PolynomialFeatures(K,interaction_only=True),m)
    try:
        r=LTMLE({"one":st(p1,"one"),"zero":st(p0,"zero")},reference="zero",n_folds=1,simultaneous=False,random_state=0,outcome_learner=poly(LogisticRegression(C=1e6,max_iter=500)),pseudo_learner=poly(LinearRegression()),treatment_learner=DummyClassifier()).fit(f,outcome="Y",treatment=tuple(f"A{k}" for k in range(K)),baseline=("W",),time_varying=((),*[(f"L{k}",) for k in range(1,K)]))
        ks=[next(k for k in r.estimates if k.startswith("ey") and x in k) for x in("one","zero")];e=r.ratio(*ks)
    except Exception as x: return key,type(x).__name__,*[np.nan]*11
    e1,e0=(r.estimates[k] for k in ks);l1,l0=1/e1.psi,1/e0.psi;N=np.bincount(ix,minlength=2**K)[None].astype(float);E=np.bincount(ix,Y,2**K)[None];h=[float(x[0]) for x in parts(n,A.mean(0),p1,p0,N,E,np.array([l1]),np.array([l0]))];v=e._default_variance()
    x=replace(e,psi=np.log(e1.psi/e0.psi),scale="difference",bounds=None,log_psi=None,skew_interval=True,influence_curve=np.asarray(e1.influence_curve)*l1-np.asarray(e0.influence_curve)*l0,variance=v,components=None,transform=None)
    M=lambda z:(float(z[0]>tr),float(z[1]<tr));L=[x._interval_limits(.05,0.)]+[replace(x,variance=v+u)._interval_limits(.05,0.) for u in h];now=np.log(e.plugin_interval)
    return key,e.support.label+("" if e.supplies_inference else " withheld"),*M(now),*[m for z in L for m in M(z)],(L[3][1]-L[3][0])/(now[1]-now[0])
if __name__=="__main__":
    c="today none plan credit chosen".split()
    with get_context("spawn").Pool(4) as p:D=pd.DataFrame(p.map(one,[(k,i) for k in sys.argv[2:] for i in range(int(sys.argv[1]))],chunksize=5),columns=["key","label"]+[a+b for a in c for b in("_l","_h")]+["len"])
    for k,g in D.groupby("key",sort=False):
        K,s,seed,kind=k.split(",");n,gg,p1,p0,q=law(int(K),int(s),int(seed),kind);print(k,"rows",n,"g",gg,"policies",p1.round(3),p0.round(3),"risks",q.round(4),len(g),g.label.value_counts().to_dict());f=g.dropna()
        print("   "+" | ".join("%s %.4f (below %.4f above %.4f)"%(a,1-f[a+"_l"].mean()-f[a+"_h"].mean(),f[a+"_l"].mean(),f[a+"_h"].mean()) for a in c),"| length over today, mean %.2f"%f.len.mean())
