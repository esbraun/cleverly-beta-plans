import warnings,numpy as np,pandas as pd
from cleverly.longitudinal import SDR,DynamicRegimen
from cleverly.longitudinal.estimator import _refit_bound,_with_support_of
from cleverly.estimators._arm_leverage import with_sparse_note
from cleverly._inference_status import CONSTANT_OUTCOME_REASON as note
from sklearn.linear_model import LinearRegression,LogisticRegression
warnings.filterwarnings("ignore")
N,m,H=9600,4,6
l=np.repeat([0,1],[N+N//H,m*(H+1)])
a=(np.arange(len(l))%(H+1)==H).astype(int)
f=pd.DataFrame(dict(W=np.tile(np.arange(len(l))%2,2),L2=np.tile(l,2),B=np.repeat([1,0],len(l)),A=np.tile(a,2)))
f["C1"]=f["C2"]=1
f.loc[len(f)-1,"C2"]=0
rule=DynamicRegimen("mix",(1,lambda h:h["L2"]),rule_kind="known")
for seed in range(4):
 f["Y"]=np.random.default_rng(seed).binomial(1,np.where(f.L2,.5,.05)).astype(float)
 f.loc[len(f)-1,"Y"]=np.nan
 hot=(f.B*f.A*f.L2==1).values
 f.loc[hot,"Y"]=0
 r=SDR({"mix":rule},g_bounds=(.1,.9),outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),censoring_learner=LogisticRegression(),n_folds=1,random_state=0).fit(f,outcome="Y",treatment=["B","A"],censoring=["C1","C2"],baseline=["W"],time_varying=[[],["L2"]])
 def share(fit,e):
  t=next(s for s in fit.steps if s.time==2)
  i=(t.clever!=0)&~hot
  v=np.mean((t.targeted[i]-t.pseudo_outcome[i])**2)
  d=v*sum(t.clever[hot]**2)/len(f)**2
  return round(d/(d+e.variance),5)
 b=_refit_bound(r,r.repeats[0],(.01,.99))
 e=r.estimate
 u=b.estimates[e.name]
 x=with_sparse_note(u,note)
 y=_with_support_of(x,e,few={e.name:None})
 print(seed,share(r.fits["mix"],e),share(b.fits["mix"],u),e.support.label,u.support.label,x.support.label,y.support.label,note in y.support.reason,note in with_sparse_note(y,note).support.reason)
