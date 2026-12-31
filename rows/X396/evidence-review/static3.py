"""Repeated ATE of two static arms, ordinary data with informative covariates; also a rare outcome."""
import sys,warnings,numpy as np,pandas as pd
warnings.filterwarnings("ignore")
from dataclasses import replace
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
def go(i,n,b,base,pa):
    r=np.random.default_rng([78,i]); X=r.normal(size=(n,2)); A=r.binomial(1,pa,n)
    Y=r.binomial(1,1/(1+np.exp(-(base+b*X[:,0]+.5*b*X[:,1]))))
    d=pd.DataFrame(dict(A=A,Y=Y,X1=X[:,0],X2=X[:,1]))
    f=TMLE(outcome_learner=LogisticRegression(),treatment_learner=LogisticRegression(),cross_fit=True,n_folds=5,repeats=3,simultaneous=False,random_state=0).fit(d,outcome="Y",treatment="A",covariates=["X1","X2"]).single()
    e=f.estimates["ate"];P=[q.estimates["ate"] for q in f.repeats]
    sk=all(p._takes_skew() for p in P)
    old=np.median([p.variance+(p.psi-e.psi)**2 for p in P]);new=np.median([p.variance+p._added+(p.psi-e.psi)**2 for p in P])
    z=replace(e,variance=e.variance+new-old,skew_interval=e.skew_interval or sk)
    L=lambda q:q[1]-q[0]
    return sk,max(p._added for p in P)>0,L(z.ci)/L(e.ci),L(P[0].ci)/L(e.ci),e.support.label=="supported",e.ci[0]<=0<=e.ci[1],z.ci[0]<=0<=z.ci[1]
for a in [(1000,2,0,.5),(1000,3,-2,.5),(500,3,-3,.3),(1000,3,-5,.1)]:
    x=np.array([go(i,*a) for i in range(40)],float); print(a,"skew in all draws %.2f added %.2f width %.4f max %.3f one-split/median %.4f supported %.2f cover main %.3f plan %.3f"%(x[:,0].mean(),x[:,1].mean(),np.median(x[:,2]),x[:,2].max(),np.median(x[:,3]),*x[:,4:].mean(0)),flush=True)
