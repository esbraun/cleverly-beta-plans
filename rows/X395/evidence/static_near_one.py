"""Package fits of cleverly-tmle: the risk ratio of two static arms where a risk is .9 or more. 5 folds, one yes/no covariate without effect, known law,
logistic nuisances. Coverage of the interval by support label ("withheld": the fit shows none).
`supported` depends on the outcomes of the draw, so read it beside the row of all fits. Arguments: fits, repeats, set of laws."""
import sys,warnings;warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from multiprocessing import get_context
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
LR=lambda:LogisticRegression(C=1e6,max_iter=500)
#  rows, chance of treatment, risk untreated, risk treated
SETS=dict(a=[(4050,50/4050,.98,.90),(4050,.03,.98,.92),(1000,.1,.98,.92),(1000,.1,.99,.95),(1000,.1,.95,.95),(1000,.05,.98,.90),(4000,.1,.99,.98)],
  b=[(500,.1,.98,.90),(1000,.05,.99,.80),(2000,.01,.98,.70),(4000,.01,.99,.85),(2000,.03,.98,.90),(8000,.01,.98,.93),(4000,.02,.95,.90),(1000,.2,.99,.97),(8000,.02,.99,.96)],
  c=[(8000,.0125,.99,.95),(8000,.02,.99,.97),(20000,.006,.99,.95),(4000,.02,.99,.93),(8000,.01,.98,.93)])
SEED=dict(a=3531,b=3531,c=3532);WHICH=sys.argv[3];L=SETS[WHICH]
def one(a):
    k,i,rep=a;n,g,q0,q1=L[k];r=np.random.default_rng([SEED[WHICH],k,i]);W=r.binomial(1,.5,n);A=r.binomial(1,g,n);Y=r.binomial(1,np.where(A==1,q1,q0))
    try: E=TMLE(outcome_learner=LR(),treatment_learner=LR(),n_folds=5,simultaneous=False,random_state=i,estimands=("rr","or","ate"),**({"repeats":rep} if rep>1 else {})).fit(pd.DataFrame(dict(Y=Y,A=A,W=W)),outcome="Y",treatment="A",covariates=["W"]).single().estimates
    except Exception as x: return [(k,s,type(x).__name__,np.nan,np.nan) for s in("rr","or","ate")]
    T=dict(rr=q1/q0,ate=q1-q0,**{"or":q1/(1-q1)/(q0/(1-q0))});out=[]
    for s,t in T.items(): e=next(v for m,v in E.items() if m.startswith(s));z=e.plugin_interval;out.append((k,s,e.support.label+("" if e.supplies_inference else " withheld"),float(z[0]>t),float(z[1]<t)))
    return out
if __name__=="__main__":
    N,rep=map(int,sys.argv[1:3])
    with get_context("spawn").Pool(4) as P:D=pd.DataFrame([x for y in P.map(one,[(k,i,rep) for k in range(len(L)) for i in range(N)],chunksize=20) for x in y],columns="k s label lo hi".split())
    for (k,s),g in D.groupby(["k","s"],sort=False): print(L[k],"repeats %d"%rep,s,len(g),"all fits %.3f |"%(1-g.lo.mean()-g.hi.mean())," | ".join("%s %d: covers %.3f (misses below %.3f, above %.3f)"%(l,len(f),1-f.lo.mean()-f.hi.mean(),f.lo.mean(),f.hi.mean()) for l,f in g.groupby("label")))
