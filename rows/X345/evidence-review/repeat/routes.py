import warnings,numpy as np,pandas as pd,inspect,traceback
from cleverly import ReplicateDesign
from cleverly.learners import GLM
from cleverly.longitudinal import LTMLE,LongitudinalData
import cleverly.longitudinal.estimator as E
from cleverly._inference_status import CONSTANT_NODE_STATUS,precedent_status
from sklearn.linear_model import LinearRegression,LogisticRegression
warnings.filterwarnings("ignore")
orig=E._parameter_status
def judge(own,*fits,**kw):
 status=orig(own,*fits,**kw)
 for t in fits:
  fr=inspect.currentframe().f_back
  while "data" not in fr.f_locals:fr=fr.f_back
  d=fr.f_locals["data"]
  y=d.outcome_at(t.horizon)
  ok=(d.weights>0)&np.isfinite(y)
  x=y[ok&(t.steps[0].clever!=0)]
  if len(x) and np.ptp(x)<=8*np.finfo(float).eps*max(abs(y[ok])):
   return precedent_status([status,CONSTANT_NODE_STATUS])
 return status
g=np.random.default_rng(345)
J=12
psu=np.repeat(np.arange(J),50);n=len(psu)
cols=tuple("jk"+str(j) for j in range(J))
a=g.integers(2,size=n)
f=pd.DataFrame(dict(A=a,W=g.normal(size=n),Y=np.where(a,g.normal(12,1,n),5.),wt=1.,psu=psu))
for j,k in enumerate(cols):f[k]=(psu!=j)*J/(J-1)
def run(kind):
 fields=dict(outcome="Y",baseline=["W"],treatment=["A"],time_varying=[[]])
 opt=dict(q_bounds=(0,100),random_state=2,n_folds=1,n_jobs=1,outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(C=np.inf))
 if kind in ("linearized","refit"):
  fields.update(weights="wt",replicates=ReplicateDesign(columns=cols,type="JK1"))
  opt.update(replicate_variance=kind)
 elif kind=="jackknife":
  fields.update(id="psu");opt.update(cluster_variance=kind)
 else:
  opt.update(n_bootstrap=30)
  if kind=="fast":
   fields.update(treatment_probabilities=np.full((n,1),.5));opt.pop("treatment_learner")
   opt.update(pseudo_learner=LinearRegression())
 d=LongitudinalData.from_frame(f,**fields)
 return LTMLE({"never":0,"always":1},reference="never",**opt).fit(d)
fast=E.run_index_bootstrap
called=[]
def logged(*args,**kw):
 called.append(1)
 return fast(*args,**kw)
E.run_index_bootstrap=logged
for event in [0,1]:
 if event:f.loc[np.flatnonzero(a==0)[0],"Y"]=10
 for kind in ["refit","linearized","jackknife","fast","slow"]:
  for fun in [orig,judge]:
   E._parameter_status=fun
   try:
    called.clear()
    r=run(kind)
    print(kind,event,fun.__name__,[(e.inference,round(e.plugin_std_error,5),e.replicate.failed_replicates if e.replicate else e.jackknife.failed_refits if e.jackknife else getattr(e.bootstrap,'diagnostic',None)) for e in r.estimates.values()],len(called),r.bootstrap.n_failed if r.bootstrap else "-")
   except Exception as ex:print(kind,fun.__name__,type(ex).__name__,str(ex)[:140])
E.run_index_bootstrap=fast
E._parameter_status=orig
