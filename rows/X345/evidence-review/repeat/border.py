import warnings,numpy as np,pandas as pd
from cleverly.longitudinal import LTMLE,SDR,DynamicRegimen
from cleverly.longitudinal.data import Repeated
from cleverly.interventions import Stochastic
from sklearn.linear_model import LinearRegression,LogisticRegression
from cleverly.estimators.serialize import dumps,loads
from cleverly.inference.results import smooth_contrast
from cleverly._inference_status import CONSTANT_NODE_STATUS as C,precedent_status
import cleverly.longitudinal.estimator as E
warnings.filterwarnings("ignore")
n=600
g=np.random.default_rng(345)
a=g.integers(2,size=n);w=g.integers(2,size=n);z=g.normal(size=n)
opt=dict(q_bounds=(0,100),n_folds=1,random_state=1,outcome_learner=LinearRegression(),treatment_learner=LogisticRegression())
dyn=DynamicRegimen("mix",(lambda h:h["W"],),rule_kind="known")
sto=DynamicRegimen("mix",(Stochastic(lambda h:np.tile([1.,0.],(len(h["W"]),1)),"s",density_kind="known"),))
def flat(data,t):
 y=data.outcome_at(t.horizon)
 ok=(data.weights>0)&np.isfinite(y)
 h=next(s for s in t.steps if s.time==t.horizon)
 x=y[ok&(h.clever!=0)]
 return len(x),bool(len(x) and np.ptp(x)<=8*np.finfo(float).eps*max(abs(y[ok])))
for kind in ["one","same","two","single","stoch","zero"]:
 v=w.copy()
 if kind=="one":v[a==1]=0
 if kind=="single":
  v[a==1]=0;v[np.flatnonzero(a==1)[0]]=1
 y=10+z
 mask=a==v
 if kind=="stoch":mask=a==0
 y[mask]=5
 if kind=="two":y[mask]+=a[mask]
 if kind=="single":y[mask&(a==0)]+=z[mask&(a==0)]
 wt=np.ones(n)
 if kind=="zero":
  i=np.flatnonzero(mask)[0];wt[i]=0;y[i]=9
 f=pd.DataFrame(dict(A=a,W=v,Y=y,wt=wt,Z=z))
 for cls in [LTMLE,SDR]:
  r=cls({"mix":sto if kind=="stoch" else dyn},**opt).fit(f,outcome="Y",treatment=["A"],baseline=["W","Z"],time_varying=[[]],weights="wt")
  t=r.fits["mix"]
  print(kind,cls.__name__,np.bincount(a[t.steps[0].clever!=0]),r.estimate.inference,flat(r.data,t))
b=g.integers(2,size=n)
f=pd.DataFrame(dict(A=a,B=b,Z=z,Y1=np.where(a,12+z,5.),Y2=np.where(a*b,8.,10+z)))
orig=E._parameter_status
def judge(own,*fits,**kw):
 status=orig(own,*fits,**kw)
 return precedent_status((status,C)) if any(flat(base.data,t)[1] for t in fits) else status
def fit():
 return LTMLE({"never":0,"always":1},reference="never",**dict(opt,n_folds=2,repeats=2)).fit(f,outcome=Repeated(["Y1","Y2"]),treatment=["A","B"],baseline=["Z"],time_varying=[[],[]])
base=fit()
E._parameter_status=judge
try:
 r=fit()
 for u in [base,r,loads(dumps(r))]:
  print([(k,e.inference) for k,e in u.estimates.items()])
  h,l=[k for k in u if k.startswith("ey") and "t=1" in k]
  d=u.contrast(lambda x:100*(x[0]-x[1]),[h,l],gradient=lambda x:np.array([100.,-100.]))
  print(d.inference,smooth_contrast({"d":d},lambda x:x[0]/100,["d"],n=n).inference,u.ratio(h,l).inference)
 print("replay",[e.inference for e in E._refit_bound(r,r.repeats[0],(.02,.98)).estimates.values()])
finally:E._parameter_status=orig
