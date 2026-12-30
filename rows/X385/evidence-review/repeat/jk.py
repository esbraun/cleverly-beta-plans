import numpy as np,warnings
from tests.unit.test_replicate_weights_longitudinal import _jk1_frame
from cleverly.longitudinal import LTMLE,DynamicRegimen,LongitudinalData
import cleverly.longitudinal.estimator as E
from sklearn.linear_model import LinearRegression,LogisticRegression
warnings.simplefilter("ignore")
f,rw=_jk1_frame(16,50,385)
d=DynamicRegimen("r",(lambda h:1.*(h["w"]>0),),rule_kind="known")
g=np.random.default_rng(385)
hot=(f.a1==1)&(f.w>0)
f["Y"]=np.where(hot,0.,g.normal(size=len(f)))
old=E._estimates;orig=E._parameter_status
def hook(data,fits,*args,**kw):
 def status(s,*xs,**opts):
  k=(data.weights>0)&(data.treatment[:,0]==1)&(xs[0].steps[-1].clever!=0)
  if mode and (mode==1 or (data.weights>0).sum()==800) and np.ptp(data.outcome[k])==0:
   return "constant_node_plugin"
  return orig(s,*xs,**opts)
 E._parameter_status=status
 return old(data,fits,*args,**kw)
E._estimates=hook
for v in [1.,0.]:
 f.loc[f.index[hot][0],"Y"]=v
 for mode in range(3):
  e=LTMLE({"r":d},replicate_variance="refit",n_folds=1,outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),random_state=1,q_bounds=(-10,10)).fit(LongitudinalData.from_frame(f,baseline=["w"],time_varying=[[]],outcome="Y",treatment=["a1"],weights="wt",replicates=rw)).estimate
  print(v,mode,e.inference,e.supplies_inference,e.replicate.failed_replicates,round(e.plugin_std_error,6),e.replicate.covariance is not None,flush=True)
