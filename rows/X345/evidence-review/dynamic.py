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
 f=pd.DataFrame(dict(W=w,A=a,Y=y))
 rule=DynamicRegimen("mix",(lambda h:h["W"],),rule_kind="known")
 for cls in [SDR,LTMLE]:
  r=cls({"mix":rule},outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),n_folds=1,random_state=0,**({"q_bounds":(-1,1000)} if not k else {})).fit(f,outcome="Y",treatment=["A"],baseline=["W"],time_varying=[[]])
  e=next(iter(r.estimates.values()))
  print(N,cls.__name__,e.psi,e.plugin_std_error,e.inference,e.support)
