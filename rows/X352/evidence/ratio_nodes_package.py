"""LTMLE fits (X334's build) of the ratio of two policies at laws of ratio_nodes_search.py, with the added part from the fit's own records
(ratio_hidden.py). plain: no factor on V, nodes summed as variances. credit: the factor alone. always: the full rule. flag: added only over 1.3
(chosen). cells: the full rule rebuilt from the counts of the treatment paths, as the search does. Treatment model: a constant per node.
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
from ratio_hidden import hidden,chosen
def fit(K,s,seed,kind,i):
    n,g,p1,p0,q=law(K,s,seed,kind);_,P,_,prod=setup(g,p1,p0);rng=np.random.default_rng([3526,K,s,i])
    A=rng.binomial(1,g,(n,K));ix=(A*2**np.arange(K)[::-1]).sum(1);Y=rng.binomial(1,q[ix]).astype(float);tr=np.log((prod(p1,0,K)*q).sum()/(prod(p0,0,K)*q).sum())
    f=pd.DataFrame({"W":rng.normal(size=n),**{f"A{k}":A[:,k] for k in range(K)},**{f"L{k}":rng.normal(size=n) for k in range(1,K)},"Y":Y})
    st=lambda p,nm:DynamicRegimen(nm,tuple(Stochastic(lambda h,u=u:np.tile([1-u,u],(len(h),1)),f"{nm}{k}",density_kind="known") for k,u in enumerate(p)),rule_kind="known")
    poly=lambda m:make_pipeline(PolynomialFeatures(K,interaction_only=True),m)
    try:
        r=LTMLE({"one":st(p1,"one"),"zero":st(p0,"zero")},reference="zero",n_folds=1,simultaneous=False,random_state=0,outcome_learner=poly(LogisticRegression(C=1e6,max_iter=500)),pseudo_learner=poly(LinearRegression()),treatment_learner=DummyClassifier()).fit(f,outcome="Y",treatment=tuple(f"A{k}" for k in range(K)),baseline=("W",),time_varying=((),*[(f"L{k}",) for k in range(1,K)]))
    except Exception as x: return None,type(x).__name__,None,(tr,)
    ks=[next(k for k in r.estimates if k.startswith("ey") and x in k) for x in("one","zero")];return r,*ks,(tr,n,A.mean(0),p1,p0,np.bincount(ix,minlength=2**K)[None].astype(float),np.bincount(ix,Y,2**K)[None])
def one(a):
    key,i=a;K,s,seed,kind=key.split(",");r,k1,k0,(tr,*cells)=fit(int(K),int(s),int(seed),kind,i)
    if r is None: return key,k1,*[np.nan]*18
    e=r.ratio(k1,k0);e1,e0=(r.estimates[k] for k in(k1,k0));b1,b0=1/e1.psi,-1/e0.psi;v=e._default_variance();R=e1._record,e0._record,b1,b0
    x=replace(e,psi=np.log(e1.psi/e0.psi),scale="difference",bounds=None,log_psi=None,skew_interval=True,influence_curve=np.asarray(e1.influence_curve)*b1+np.asarray(e0.influence_curve)*b0,variance=v,components=None,transform=None,_record=None)
    T=hidden(*R);h=[0.,hidden(*R,credit=False,nodes=False),hidden(*R,nodes=False),T,chosen(T,v,e1._record.decisions)];cell=float(parts(*cells,np.array([b1]),np.array([-b0]))[2][0])
    M=lambda z:(float(z[0]>tr),float(z[1]<tr));L=[replace(x,variance=v+u)._interval_limits(.05,0.) for u in h+[cell]];now=np.log(e.plugin_interval)
    return key,e.support.label+("" if e.supplies_inference else " withheld"),*M(now),*[m for z in L for m in M(z)],(L[4][1]-L[4][0])/(now[1]-now[0]),float(h[4]>0),np.sqrt(1+T/v),np.sqrt(1+cell/v)
if __name__=="__main__":
    c="today none plain credit always flag cells".split()
    with get_context("spawn").Pool(4) as p:D=pd.DataFrame(p.map(one,[(k,i) for k in sys.argv[2:] for i in range(int(sys.argv[1]))],chunksize=5),columns=["key","label"]+[a+b for a in c for b in("_l","_h")]+["len","flagged","factor","factor_cells"])
    F=lambda f,a:"%s %.4f (%.4f, %.4f)"%(a,1-f[a+"_l"].mean()-f[a+"_h"].mean(),f[a+"_l"].mean(),f[a+"_h"].mean())
    for k,g in D.groupby("key",sort=False):
        K,s,seed,kind=k.split(",");n,gg,p1,p0,q=law(int(K),int(s),int(seed),kind);print(k,"rows",n,"g",gg,"policies",p1.round(3),p0.round(3),"risks",q.round(4),len(g),g.label.value_counts().to_dict());f=g.dropna(subset=["len"]);u=f[f.flagged==0]
        print("   "+" | ".join(F(f,a) for a in c),"| length over today, mean %.2f | flagged %.3f, others: %s | SE factor, median and mean: records %.3f %.3f, cell means %.3f %.3f"%(f.len.mean(),f.flagged.mean(),F(u,"none") if len(u) else "none",f.factor.median(),f.factor.mean(),f.factor_cells.median(),f.factor_cells.mean()))
