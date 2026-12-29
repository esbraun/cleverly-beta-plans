import warnings,numpy as np,pandas as pd
from cleverly.longitudinal import SDR,LTMLE,DynamicRegimen
from sklearn.linear_model import LinearRegression,LogisticRegression
warnings.filterwarnings("ignore")
for N,m,H,k in [(12000,4,5,30),(2000,4,5,30),(400,2,4,0)]:
 w=np.repeat([0,1],[N+N//H,m*(H+1)])
 a=np.r_[np.arange(len(w))%(H+1)==H].astype(int)
 y=np.zeros(len(a))
 y[np.flatnonzero((a+w)==0)[:k]]=1
 if not k:y[w==0]=np.random.default_rng(4).integers(3,8,sum(w==0))
 f=pd.DataFrame(dict(W=np.tile(np.arange(len(w))%2,2),L2=np.tile(w,2),B=np.repeat([1,0],len(w)),A=np.tile(a,2),Y=np.tile(y,2)))
 f["C1"]=f["C2"]=1; f.loc[len(f)-1,["C2","Y"]]=[0,np.nan]; rule=DynamicRegimen("mix",(1,lambda h:h["L2"]),rule_kind="known")
 for cls in [SDR,LTMLE]:
  r=cls({"mix":rule},outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),censoring_learner=LogisticRegression(),n_folds=1,random_state=0,**({"q_bounds":(-1,1000)} if not k else {})).fit(f,outcome="Y",treatment=["B","A"],censoring=["C1","C2"],baseline=["W"],time_varying=[[],["L2"]])
  e=next(iter(r.estimates.values()))
  print(N,cls.__name__,e.psi,e.plugin_std_error,e.inference,e.support.label,e.support.reason[:150])
