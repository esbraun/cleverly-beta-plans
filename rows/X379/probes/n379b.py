import numpy as np
from scipy.special import expit
from cleverly.estimators import ep
from cleverly.learners.parametric import ParametricMechanism,ParametricOutcome
g=np.random.default_rng(0)
x=g.normal(size=400); a=g.integers(0,2,400).astype(float); w=1+g.random(400)
z=np.column_stack([np.ones(400),x]); q=expit(x*.5)
for separated in [False,True]:
 y=(x>0).astype(float) if separated else g.binomial(1,q)
 d=ep.Debiasing(None,y,1-y,None,None)
 for name,fn in [('mechanism',lambda:ParametricMechanism().fit(q[:,None],y,w).coef_),('outcome',lambda:ParametricOutcome().fit(np.c_[a,x],y,w).coef_),('debias',lambda:ep.debias(y=y,treatment=a,observed=(a+x!=0),initial_observed=q,initial_t=q,initial_r=q,weight=w,design=z,pair=(1.,0.),scale='log_ratio').coefficients),('final_stage',lambda:ep.final_stage(d,z,w,'log_ratio')[0])]:
  try:print(name,separated,[b.hex() for b in fn()])
  except Exception as e:print(name,separated,type(e).__name__,str(e)[:78])
