import numpy as np
from cleverly import effect_curves as ec
from tests.unit.test_score_assessment_tmle import six,TIGHT_BOUNDS,six_scores
f,D,d=six(TIGHT_BOUNDS)
for scale in ('difference','log_ratio'):
 for u in (1.,1e-10,1e10):
  s={k:u*x for k,x in six_scores(d).items()}
  p=ec._target_scores(f,D,list(s.values()),scale=scale,pair=(1.,0.)).pooled
  a=ec.score_assessment(f,D,s,scale=scale)
  axis=ec._axis
  ec._axis=lambda k,s,w:axis(k,s,w)._replace(z=s,back=np.eye(2))
  b=ec._one_step_estimates(p.q_t,p.q_r,p.targeted_t,p.targeted_r,s,scale=scale,weights=D.weights)
  ec._axis=axis
  z=np.array([y for k in s for y in b[k].values()])[[0,1,2,4,5,6,3]]
  diff=abs(z-[e.psi for _,_,e in a.rows()])
  factor=max(1,u**(2 if scale=="difference" else 1))
  print(scale,u,"%.3g"%diff.max(),"%.3g"%max(diff*np.array([1/factor,1,u]*2+[1/factor])))

