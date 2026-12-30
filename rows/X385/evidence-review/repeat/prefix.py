import warnings,numpy as np,pandas as pd
from cleverly.longitudinal import SequentialGComputation,SequentialIPW,DynamicRegimen
from cleverly.learners import GLM
warnings.simplefilter("ignore")
d=DynamicRegimen("r",(lambda h:1.*(h["W"]>.5),1),rule_kind="known")
for cls in [SequentialIPW,SequentialGComputation]:
 for seed in range(385,388):
  g=np.random.default_rng(seed);n=800
  a,b=g.integers(2,size=(2,n));w=g.random(n)
  y=g.binomial(1,.1,n);z=np.where(y,np.nan,g.binomial(1,np.where(a,0,.15)))
  f=pd.DataFrame(dict(A=a,B=np.where(y,np.nan,b),W=w,Y=y,Z=z))
  kw=dict(outcome_learner=GLM(),pseudo_learner=GLM(family="gaussian")) if cls is SequentialGComputation else dict(treatment_learner=GLM())
  r=cls({"r":d},random_state=0,n_folds=1,**kw).fit(f,outcome=["Y","Z"],treatment=["A","B"],baseline=["W"],time_varying=[[],[]])
  x=next(x for x in r.fits.values() if x.horizon==2)
  k=x.steps[-1].clever!=0
  print(cls.__name__,seed,[e.inference for e in r.estimates.values()],int(k.sum()),np.ptp(z[k]),np.ptp(z[k&(a==1)]))

