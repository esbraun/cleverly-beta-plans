"""Package fits of the withholding rule: an interval is shown when both sides of the rows where the policies differ show two outcome values."""
import sys,warnings;warnings.filterwarnings("ignore");sys.path.insert(0,".")
import numpy as np,pandas as pd
from dataclasses import replace
from multiprocessing import get_context
from sklearn.linear_model import LogisticRegression,LinearRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
from cleverly.estimators import TMLE
from cleverly.interventions import Static,Rule
from cleverly.inference import implied_correlation
from cleverly.longitudinal import LTMLE,DynamicRegimen
LR=lambda:LogisticRegression(C=1e6,max_iter=500)
IX=lambda:make_pipeline(PolynomialFeatures(2,interaction_only=True),LR())
#        rows, share of S, treated, risk outside S, risks in S treated and untreated, fits
LAWS={"subset_pair":(1000,.10,.5,.20,.15,.10,4000),"hidden_side":(6000,.10,.10,.20,.03,.05,4000),"both_sparse":(1000,.05,.3,.20,.10,.05,2000),"regimens":(6000,.10,.10,.20,.03,.05,2000)}
def rule(W): return (np.asarray(W["S"])==0).astype(float)
def rule2(h): return (np.asarray(h["S"])==0).astype(float)
def one(a):
    c,i=a;n,pw,g,qo,q1,q0,_=LAWS[c];rng=np.random.default_rng([3343,list(LAWS).index(c),i]);S=rng.binomial(1,pw,n);A=rng.binomial(1,g,n);tr=pw*(q1-q0)
    if c=="regimens":
        A1=rng.binomial(1,.5,n);W=rng.normal(size=n);Y=rng.binomial(1,np.where(S==1,np.where(A==1,q1,q0),qo));f=pd.DataFrame(dict(W=W,A1=A1,S=S,A2=A,Y=Y))
        r=LTMLE({"always":(1,1),"adapt":DynamicRegimen("adapt",(1,rule2),rule_kind="known")},reference="adapt",n_folds=1,simultaneous=False,random_state=0,outcome_learner=IX(),pseudo_learner=LinearRegression(),treatment_learner=LR()).fit(f,outcome="Y",treatment=("A1","A2"),baseline=("W",),time_varying=((),("S",)));m=(S==1)&(A1==1)
    else:
        Y=rng.binomial(1,np.where(S==1,np.where(A==1,q1,q0),qo));f=pd.DataFrame(dict(Y=Y,A=A,S=S));m=S==1
        r=TMLE(outcome_learner=IX(),treatment_learner=LR(),cross_fit=False,simultaneous=False,estimands=None,random_state=0,interventions=[Static(1),Rule(rule,name="rule",rule_kind="known")]).fit(f,outcome="Y",treatment="A",covariates=["S"]).single()
    e=[v for k,v in r.estimates.items() if k.startswith("ate")][0]
    if "[rule" in e.name: tr=-tr
    if e.inference!="influence_curve" or e.components is None: return c,"other "+e.inference,False,*[np.nan]*4
    shown=all(np.unique(Y[m&(A==k)]).size>1 for k in(0,1))
    rr=implied_correlation(e._default_variance(),e.components[0].variance,e.components[1].variance)
    x=replace(e,components=None,skew_interval=True) if rr>.3 else e;l,h=x.ci
    return c,e.support.label,shown,float(l>tr),float(h<tr),float(not e.ci[0]<=tr<=e.ci[1]),rr
if __name__=="__main__":
    with get_context("spawn").Pool(4) as P:D=pd.DataFrame(P.map(one,[(c,i) for c in LAWS for i in range(LAWS[c][-1])],chunksize=20),columns="c label shown lo hi mover r".split())
    for c,g in D.groupby("c",sort=False):
        s=g[g.shown];h=g[~g.shown&g.lo.notna()]
        print(c,len(g),g.label.value_counts().to_dict(),"r %.3f"%g.r.median(),"| all fits: new covers %.4f, MOVER %.4f | withheld %.4f (new would cover %.3f there) | shown: new covers %.4f, below %.4f above %.4f, MOVER %.4f"%(1-g.lo.mean()-g.hi.mean(),1-g.mover.mean(),1-g.shown.mean(),1-h.lo.mean()-h.hi.mean(),1-s.lo.mean()-s.hi.mean(),s.lo.mean(),s.hi.mean(),1-s.mover.mean()))
