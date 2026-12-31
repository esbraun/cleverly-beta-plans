import numpy as np, pandas as pd, warnings
from cleverly.estimators import TMLE
from sklearn.linear_model import LogisticRegression as LR
from collections import Counter
for known,n,s in [(True,1200,.08),(False,6000,.04)]:
 c=Counter()
 for i in range(400):
  r=np.random.default_rng([4111,i]); x=r.binomial(1,s,n); g=np.where(x,.01,.5)
  a=r.binomial(1,g); y=r.binomial(1,.1+.55*x*a)
  d=pd.DataFrame(dict(A=a,Y=y,X=x))
  with warnings.catch_warnings(record=True) as w:
   warnings.simplefilter("always")
   f=TMLE(cross_fit=False,estimands=("ey1",),outcome_learner=LR(C=1e6),treatment_learner=LR(C=1e6),g_bounds=(.005,.995) if known else (.05,.95),random_state=i).fit(d,outcome="Y",treatment="A",covariates=["X"],**({"treatment_probabilities":g} if known else {})).single()
   e=f["ey1"]
   warn=tuple(sorted(set(z.category.__name__ for z in w if z.category!=FutureWarning)))
   if i==0 or (i<10 and (x*a).sum()==0):print(known,i,x.sum(),(x*a).sum(),e.support, e.plugin_interval,warn,flush=True)
   c[e.support.label,e.supplies_inference,(x*a).sum()==0,warn,x.mean()<.05 if not known else True,bool(e.plugin_interval[0]<=.1+.55*s<=e.plugin_interval[1])]+=1
 print(known,c,flush=True)
