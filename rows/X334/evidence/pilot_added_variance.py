"""Package fits of the new rule with the added variance of a side that shows one outcome value or no row (names as in the plan)."""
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
LAWS={"subset_pair":(1000,.10,.5,.20,.15,.10,4000),"hidden_side":(6000,.10,.10,.20,.03,.05,4000),"both_sparse":(1000,.05,.3,.20,.10,.05,1500),"empty_side":(6000,.008,.05,.20,.40,.10,1500),"two_ways":(2000,.4,.5,.1,.13,.1,1500),"regimens":(6000,.10,.10,.20,.03,.05,1000)}
def rule(W): return (np.asarray(W["S"])==0).astype(float)
def r1(W): return (np.asarray(W["X"])<.4).astype(float)
def r2(W): return (np.asarray(W["X"])>.98).astype(float)
def fit(f,cov,plans,q): return TMLE(outcome_learner=q,treatment_learner=LR(),cross_fit=False,simultaneous=False,estimands=None,random_state=0,interventions=plans).fit(f,outcome="Y",treatment="A",covariates=cov).single()
def one(a):
    c,i=a;n,pw,g,qo,q1,q0,_=LAWS[c];rng=np.random.default_rng([3344,list(LAWS).index(c),i]);S=rng.binomial(1,pw,n);A=rng.binomial(1,g,n);tr=pw*(q1-q0);Y=rng.binomial(1,np.where(S==1,np.where(A==1,q1,q0),qo))
    rows=S==1;gh=np.where(rows,max(A[rows].mean(),.5/n) if rows.any() else g,g);w=np.ones(n);known=1.
    if c=="two_ways":
        X=rng.uniform(size=n);Y=rng.binomial(1,np.where(A==1,q1,q0));f=pd.DataFrame(dict(Y=Y,A=A,X=X));gap=r1(f)-r2(f);tr=.38*.03;gh=np.full(n,A.mean());r=fit(f,["X"],[Rule(r1,name="one",rule_kind="known"),Rule(r2,name="two",rule_kind="known")],LR());first="[two"
    elif c=="regimens":
        A1=rng.binomial(1,.5,n);W=rng.normal(size=n);f=pd.DataFrame(dict(W=W,A1=A1,S=S,A2=A,Y=Y));rows=rows&(A1==1);gap=rows.astype(float);gh=np.full(n,max(A[rows].mean(),.5/n))*.5;known=.5;first="[adapt"
        r=LTMLE({"always":(1,1),"adapt":DynamicRegimen("adapt",(1,lambda_rule),rule_kind="known")},reference="adapt",n_folds=1,simultaneous=False,random_state=0,outcome_learner=IX(),pseudo_learner=LinearRegression(),treatment_learner=LR()).fit(f,outcome="Y",treatment=("A1","A2"),baseline=("W",),time_varying=((),("S",)))
    else:
        f=pd.DataFrame(dict(Y=Y,A=A,S=S));gap=rows.astype(float);first="[rule";r=fit(f,["S"],[Static(1),Rule(rule,name="rule",rule_kind="known")],IX())
    e=[v for k,v in r.estimates.items() if k.startswith("ate")][0]
    if first in e.name: tr=-tr
    if e.inference!="influence_curve" or e.components is None: return c,"other "+e.inference,"",*[np.nan]*8
    h=0.;state="both values"
    for lev in(0,1):
        glev=gh if lev else known*1.-gh
        for s in(-1,1):
            unit=np.sign(gap)==s
            if not unit.any(): continue
            y=Y[unit&(A==lev)]
            if y.size and np.unique(y).size>1: continue
            state="empty" if not y.size else ("constant" if state!="empty" else state);p=1-.025**(1/y.size) if y.size else .5;v=min(p,.5)*(1-min(p,.5)) if y.size else 1.
            # observed rows carry the sum of squared gaps for LTMLE's second node; the first node's weight is squared in
            h+=v*np.sum(gap[unit]**2/glev[unit])*(1/known if known<1 else 1)
    rr=implied_correlation(e._default_variance(),e.components[0].variance,e.components[1].variance);x=y=e
    if rr>.3: x=replace(e,components=None,skew_interval=True);y=replace(x,variance=e.variance+h/n**2)
    M=lambda z:(float(z.ci[0]>tr),float(z.ci[1]<tr))
    return c,e.support.label,state,*M(e),*M(x),*M(y),rr,y.std_error/e.std_error
def lambda_rule(h): return (np.asarray(h["S"])==0).astype(float)
if __name__=="__main__":
    with get_context("spawn").Pool(4) as P:D=pd.DataFrame(P.map(one,[(c,i) for c in LAWS if len(sys.argv)<2 or c in sys.argv[1:] for i in range(LAWS[c][-1])],chunksize=20),columns="c label state ml mh nl nh al ah r len".split())
    for c,g in D.groupby("c",sort=False):
        k=g[g.state!="both values"];cov=lambda d,a:1-d[a+"l"].mean()-d[a+"h"].mean()
        print(c,len(g),g.label.value_counts().to_dict(),g.state.value_counts().to_dict(),"r %.3f"%g.r.median(),"| MOVER %.4f plain new %.4f with added variance %.4f (below %.4f above %.4f) | hidden samples %.3f: plain %.3f added %.3f, SE factor median %.2f"%(cov(g,"m"),cov(g,"n"),cov(g,"a"),g.al.mean(),g.ah.mean(),len(k)/len(g),cov(k,"n"),cov(k,"a"),k.len.median()))
