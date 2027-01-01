"""Fold-targeted single splits under a tight cap: can any estimate read supported?"""
import warnings;warnings.simplefilter('ignore')
import collections
import numpy as np,pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
C=collections.Counter()
for n in (600,2000):
  for cap in (1,2,50):
    for cv in (False,True):
      for s in range(3):
        r0=np.random.default_rng([7,s,n]);x=r0.normal(size=n);a=r0.binomial(1,1/(1+np.exp(-.3*x)));y=r0.binomial(1,.3*(1+.5*a))
        r=TMLE(estimands=('ate',),outcome_learner=LogisticRegression(),treatment_learner=LogisticRegression(),n_folds=5,targeting_scheme='fold',cv_evaluation=cv,max_iter=cap,random_state=1,simultaneous=False).fit(pd.DataFrame(dict(X=x,A=a,Y=y)),outcome='Y',treatment='A',covariates=['X']).single()
        o,f=r.estimator.retarget(r.data,r.repeats[0].nuisance,estimands=('ate',))
        g=f['mean'];C[cap,cv,g.converged,g.failure,sum(not k.converged for k in g.folds or ())>0,o['ate'].support.label]+=1
        last=o['ate'].support.reason
for k,v in C.items():print(v,k)
print(last[:500])
