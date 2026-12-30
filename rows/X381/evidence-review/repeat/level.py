import numpy as np
from cleverly import effect_curves as ec
from tests.unit.test_score_assessment_tmle import six,TIGHT_BOUNDS,six_scores
f,D,d=six(TIGHT_BOUNDS)
axis=ec._axis
for u in np.random.default_rng(381).permutation([1e-4,1e-5,1e-6]):
 s={k:1+u*x for k,x in six_scores(d).items()}
 p=ec._target_scores(f,D,list(s.values()),scale="difference",pair=(1.,0.)).pooled
 a=ec.score_assessment(f,D,s,scale="difference")
 for mode in ("new","raw","wrongmap"):
  if mode=="raw":ec._axis=lambda k,s,w:axis(k,s,w)._replace(z=s,back=np.eye(2))
  if mode=="wrongmap":ec._axis=lambda k,s,w:axis(k,s,w)._replace(back=np.eye(2))
  try:
   b=ec._one_step_estimates(p.q_t,p.q_r,p.targeted_t,p.targeted_r,s,scale="difference",weights=D.weights)
   z=np.array([y for k in s for y in b[k].values()])[[0,1,2,4,5,6,3]]
   diff=z-[e.psi for _,_,e in a.rows()]
   print(u,mode,max(abs(diff*np.array([1,1,u]*2+[1]))),max(abs(diff[[2,5]]*u)))
  except Exception as exc:print(type(exc).__name__)
  finally:ec._axis=axis

