"""For X334: package fits of a difference of two policies whose correlation is under .3, so that it keeps MOVER."""
import warnings;warnings.filterwarnings("ignore")
import numpy as np
from multiprocessing import get_context
from cleverly.estimators import TMLE
from cleverly.interventions import Rule,Stochastic
from cleverly.inference import implied_correlation
from pilot import IX,LR,rule
LAWS=((1000,.13,.05,(.13,.02),(.02,.6)),(3000,.2,.05,(.1,.01),(.01,.4)),(1000,.14,.05,(.08,.03),(.01,.9)))
def one(a):
    k,i=a;n,pw,g,qo,qs=LAWS[k];rng=np.random.default_rng([3340,k,i]);S=rng.binomial(1,pw,n);A=rng.binomial(1,g,n);Y=rng.binomial(1,np.where(S==1,np.where(A==1,qs[1],qs[0]),np.where(A==1,qo[1],qo[0])))
    import pandas as pd
    chance=lambda W:np.tile([1-g,g],(len(W),1))
    r=TMLE(outcome_learner=IX(),treatment_learner=LR(),cross_fit=False,simultaneous=False,estimands=None,random_state=0,interventions=[Rule(rule,name="rule",rule_kind="known"),Stochastic(chance,name="course",density_kind="known")]).fit(pd.DataFrame(dict(Y=Y,A=A,S=S)),outcome="Y",treatment="A",covariates=["S"]).single()
    e=[v for x,v in r.estimates.items() if x.startswith("ate")][0];tr=(1-pw)*(1-g)*(qo[1]-qo[0])-pw*g*(qs[1]-qs[0])
    if "[course" in e.name: tr=-tr
    if not e.supplies_inference or e.components is None: return k,np.nan,0.,0.,e.support.label,""
    y=Y[(S==1)&(A==1)];lo,hi=e.ci
    return k,implied_correlation(e._default_variance(),*(c.variance for c in e.components)),float(lo<=tr<=hi),float(y.size==0 or y.min()==y.max()),e.support.label,e.interval_scale
if __name__=="__main__":
    with get_context("spawn").Pool(3) as P:R=P.map(one,[(k,i) for k in range(len(LAWS)) for i in range(1000)],chunksize=20)
    for k,l in enumerate(LAWS):
        Q=[x for x in R if x[0]==k and x[5]];r,c,h=(np.array([x[j] for x in Q]) for j in(1,2,3))
        print(l,len(Q),"fits with an interval,",{x[5] for x in Q},{x[4] for x in Q},"r %.3f, under .3 in %.3f | coverage %.3f; one side constant in %.3f, coverage there %.3f, else %.3f"%(np.median(r),(r<=.3).mean(),c.mean(),h.mean(),c[h==1].mean(),c[h==0].mean()))
