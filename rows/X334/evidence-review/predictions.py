"""Major 2: the added variance from the fit's own initial predictions and mechanism, beside the pilots' cell means. Laws of pilot_ties.py
(h, k) and pilot_reach.py (hidden_side, two_parts). Outcome models: sat = saturated with the noise covariate (the pilots' model),
main = main effects only, boost = gradient boosting. cf = 5 folds.
Columns: mover, none, no3 = plan without the third set, cell = the pilots' calculation, own = the fit's own predictions,
same = share of fits in which cell and own give one added variance to 1e-9, below = share in which own is smaller by over 1%.
Arguments: fits, law:model:fold ..."""
from pathlib import Path
import sys,warnings;warnings.filterwarnings("ignore");H_=Path(__file__).resolve().parent;sys.path[:0]=[str(H_),str(H_.parent/"evidence")]
import numpy as np,pandas as pd
from dataclasses import replace
from multiprocessing import get_context
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
from cleverly.estimators import TMLE
from cleverly.interventions import Static,Rule
from hidden_variance import group
LR=lambda:LogisticRegression(C=1e6,max_iter=500)
OUT=dict(sat=lambda:make_pipeline(PolynomialFeatures(2,interaction_only=True),LR()),main=LR,boost=lambda:HistGradientBoostingClassifier(max_iter=60,max_leaf_nodes=8,min_samples_leaf=10,random_state=0))
L={"h":(6000,.0033,.05,(.1,.1,.1),[(.2,.2),(.95,.95),(.04,.04)]),"k":(6000,.0033,.05,(.1,.1,.1),[(.2,.2),(.8,.8),(.04,.04)]),
"hidden":(6000,0,.10,(.1,.1,.1),[(.2,.2),(.5,.5),(.05,.03)]),"two_parts":(6000,.01,.02,(.1,.5,.05),[(.2,.2),(.3,.3),(.2,.1)])}
def rule(W): return ((np.asarray(W["S"]))==0).astype(float)
def one(a):
    key,mod,cf,i=a;n,wa,wb,g,q=L[key];rng=np.random.default_rng([66,sum(map(ord,key)),i]);k=rng.choice(3,n,p=[1-wa-wb,wa,wb]);g=np.array(g);q=np.array(q);A=rng.binomial(1,g[k]);Y=rng.binomial(1,q[k,A]).astype(float)
    f=pd.DataFrame(dict(Y=Y,A=A,S=(k>0)*1.,V=rng.normal(size=n)));cov=["S","V"]
    if wa: f["B"]=(k==1)*1.;cov.append("B")
    tr=wa*(q[1,1]-q[1,0])+wb*(q[2,1]-q[2,0])
    kw=dict(cross_fit=True,n_folds=5) if cf=="cf" else dict(cross_fit=False)
    try:r=TMLE(outcome_learner=OUT[mod](),treatment_learner=DummyClassifier() if key in"hk" else LR(),simultaneous=False,estimands=None,random_state=0,interventions=[Static(1),Rule(rule,name="rule",rule_kind="known")],**kw).fit(f,outcome="Y",treatment="A",covariates=cov).single()
    except Exception as x: return key,mod,cf,"fail:"+type(x).__name__+str(x)[:200],*[np.nan]*9
    e=[v for kk,v in r.estimates.items() if kk.startswith("ate")][0]
    if "[rule" in e.name: tr=-tr
    if e.components is None or not e.supplies_inference: return key,mod,cf,"other:"+str(e.inference),*[np.nan]*9
    N=r.nuisance;lb=5/(np.sqrt(n)*np.log(n));gh=np.clip(N.propensity.values[:,N.propensity.column_for(1.)],lb,1-lb);gap=(k>0)*1.
    cm=lambda lv:pd.Series(np.where(A==lv,Y,np.nan)).groupby(k).transform("mean").fillna(.5).to_numpy()
    def add(Q,res): return sum(group(gap,gl,np.where(A==lv,Y,np.nan),np.where(A==lv,res,0),n,None,None if Q is None else Q[lv]) for lv,gl in((1,gh),(0,1-gh)))
    C={0:cm(0),1:cm(1)};O={0:N.outcome.arms[0.],1:N.outcome.arms[1.]};rc=Y-np.where(A==1,C[1],C[0]);ro=Y-np.where(A==1,O[1],O[0])
    a0,a1,a2=add(None,ro),add(C,rc),add(O,ro);b=replace(e,components=None,skew_interval=True);c=lambda z:float(z.ci[0]<=tr<=z.ci[1]);X=lambda v:c(replace(b,variance=e.variance+v))
    return key,mod,cf,e.support.label,c(e),c(b),X(a0),X(a1),X(a2),float(abs(a1-a2)<=1e-9*max(a1,a2,1e-30)),float(a2<.99*a1),np.sqrt(1+a1/e.variance),np.sqrt(1+a2/e.variance)
if __name__=="__main__":
    with get_context("spawn").Pool(4) as P:D=pd.DataFrame(P.map(one,[(*x.split(":"),i) for x in sys.argv[2:] for i in range(int(sys.argv[1]))],chunksize=10),columns="k m cf label mover none no3 cell own same below se_cell se_own".split())
    for c,h in D.groupby(["k","m","cf"],sort=False): print(c,len(h),h.label.value_counts().to_dict(),h.iloc[:,4:].mean().round(3).to_dict(),flush=True)
