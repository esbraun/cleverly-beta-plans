"""Treat all against 'treat only when V > 2' (2.3% of rows): nearly two static arms, but they share rows. No effect."""
import sys,warnings;warnings.filterwarnings("ignore");sys.path.insert(0,".")
import numpy as np,pandas as pd
from dataclasses import replace
from multiprocessing import get_context
from cleverly.estimators import TMLE
from cleverly.interventions import Static,Rule
from cleverly.inference import implied_correlation
from reach_package import LR
from hidden_variance import group
def rule(W): return (np.asarray(W["V"])>2).astype(float)
def one(a):
    n,q,sl,i=a;rng=np.random.default_rng([8,n,int(q*1000),int(sl*10),i]);V=rng.normal(size=n);A=rng.binomial(1,1/(1+np.exp(-sl*V)));Y=rng.binomial(1,q,n).astype(float);f=pd.DataFrame(dict(Y=Y,A=A,V=V))
    r=TMLE(outcome_learner=LR(),treatment_learner=LR(),cross_fit=False,simultaneous=False,estimands=None,random_state=0,interventions=[Static(1),Rule(rule,name="rule",rule_kind="known")]).fit(f,outcome="Y",treatment="A",covariates=["V"]).single()
    e=[v for k,v in r.estimates.items() if k.startswith("ate")][0]
    if e.components is None or not e.supplies_inference: return n,q,sl,"other",*[np.nan]*7
    g=LR().fit(V[:,None],A).predict_proba(V[:,None])[:,1];Z=np.column_stack([A,V]);qm=LR().fit(Z,Y);Q=qm.predict_proba(Z)[:,1];QL=lambda lv:qm.predict_proba(np.column_stack([np.full(n,lv),V]))[:,1];gap=(V<=2)*1.
    ad=sum(group(gap,gl,np.where(A==lv,Y,np.nan),np.where(A==lv,Y-Q,0),n,None,QL(lv)) for lv,gl in((1,g),(0,1-g)))
    b=replace(e,components=None,skew_interval=True);x=replace(b,variance=e.variance+ad);c=lambda z:float(z.ci[0]<=0<=z.ci[1]);L=lambda z:z.ci[1]-z.ci[0]
    return n,q,sl,e.support.label,c(e),c(b),c(x),L(b)/L(e),L(x)/L(e),implied_correlation(e._default_variance(),e.components[0].variance,e.components[1].variance),0
if __name__=="__main__":
    with get_context("spawn").Pool(4) as P:D=pd.DataFrame(P.map(one,[(n,q,s,i) for n,q,s in((1000,.05,1.),(4000,.02,1.),(4000,.1,1.)) for i in range(400)],chunksize=10),columns="n q slope label mover none added none_len added_len r z".split())
    for k,g in D.groupby(["n","q","slope"],sort=False): print(k,g.label.value_counts().to_dict(),g.iloc[:,4:-1].mean().round(3).to_dict())
