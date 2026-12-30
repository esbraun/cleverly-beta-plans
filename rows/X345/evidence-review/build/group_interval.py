# X345 review finding 1: a group whose control arm is constant keeps its interval.
import sys,warnings; warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from sklearn.linear_model import LinearRegression,LogisticRegression
import cleverly as c, inspect
import cleverly.targeting_curves as tc
from cleverly.estimators import TMLE
miss=tot=0
for seed in range(20):
    r=np.random.default_rng(seed); n=600
    w=r.normal(size=n); a=r.binomial(1,.5,n); wt=r.uniform(.5,2,n)
    s=w+0.0
    rank=np.argsort(np.argsort(-s)); 
    y=np.where(a==1, r.gamma(2,2.5,n), r.gamma(2,2.,n))
    order=np.argsort(-s); cw=np.empty(n); cw[order]=np.cumsum(wt[order])/wt.sum()
    # the fourth fifth (0.6,0.8], with a margin: the control arm costs 5
    y[(a==0)&(cw>.58)&(cw<.82)]=5.
    d=pd.DataFrame(dict(W=w,A=a,Y=y,wt=wt))
    fit=TMLE(estimands=("ate",),outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),random_state=1,q_bounds=(0.,100.)).fit(d,outcome="Y",treatment="A",covariates=["W"],weights="wt").single()
    res=tc.targeting_fit(fit,fit.data,{"s":s},pair=(1.,0.),n_half_samples=200,random_state=1)
    e=pd.DataFrame(res.estimates); g=e[(e.quantity=="group_effect")]
    row=g[np.isclose(g.q,.8)].iloc[0]; tot+=1; miss+=np.isfinite(row.std_error)
    if seed<3: print(g[["q","estimate","std_error","status","status_reason"]].to_string())
print("constant group shown with an interval:",miss,"of",tot)
