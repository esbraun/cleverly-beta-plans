import numpy as np,pandas as pd,warnings
from cleverly.longitudinal import SequentialGComputation, DynamicRegimen
from cleverly.interventions import Stochastic
from cleverly.learners import GLM
warnings.simplefilter("ignore")
a,w=np.repeat([[0,0],[0,1],[1,0],[1,1]],[150,50,50,150],axis=0).T
s=Stochastic(lambda h:np.tile([.75,.25],(len(h["W"]),1)),"s",density_kind="known")
g=np.random.default_rng(389); y=np.where(a*w,0.,g.uniform(9,11,len(a)))
for t in range(3):
 wt=np.ones(400); c=np.ones(400)
 if t: wt=np.tile([0.,2.,.5,1.5,1.],80); c[4::10]=0
 if t==2: wt[210]=1.1
 x=np.column_stack((np.ones(400),w,a))
 v=wt*c; b=np.array([1,np.average(w,weights=wt),.25])
 z=v*(x@np.linalg.solve(x.T@(v[:,None]*x),b))
 keep=abs(z)>1e-10*max(abs(z))
 def fit(y,k=1):
  f=pd.DataFrame(dict(A=a,W=w,Y=np.where(c,y,np.nan),C=c,wt=wt))
  return SequentialGComputation({"s":DynamicRegimen("s",(s,))},outcome_learner=GLM(family="gaussian"),
   q_bounds=(-100,2000),random_state=0,n_folds=k).fit(f,outcome="Y",treatment=["A"],baseline=["W"],
   time_varying=[[]],weights="wt",censoring=["C"] if t else None)
 r=fit(y)
 print(t,r.estimate.supplies_inference,keep.sum(),keep[(a==1)&(w==0)].sum(),round(r.estimate.psi,6),round(z@y,6),flush=True)
 for j in [201,204,210,255]:
  dy=(np.arange(400)==j)*.1
  assert abs(fit(y+dy).estimate.psi-r.estimate.psi-z@dy)<1e-8
try: fit(y,2)
except Exception as e: print(type(e).__name__,str(e)[:120])
