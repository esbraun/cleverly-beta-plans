import numpy as np,pandas as pd,warnings
from cleverly.longitudinal import LTMLE,DynamicRegimen
from cleverly.msm import MSM
from sklearn.linear_model import LinearRegression,LogisticRegression
warnings.simplefilter("ignore")
def design(label,t,h):
 v=np.asarray(h["V"])
 return np.column_stack((1-v,v))
d=DynamicRegimen("r",(lambda h:1.*(h["W"]>.5),),rule_kind="known")
model=MSM(design=design,terms=("low","high"),link="identity",design_kind="known")
for prob in [.01,.05]:
 rows=[]
 for s in range(120):
  g=np.random.default_rng(38500+s)
  a,v=g.integers(2,size=(2,400)); w=g.random(400)
  on=(a==1)&(w>.5); hot=on&(v==1)
  y=np.where(hot,10/prob*g.binomial(1,prob,400),g.gamma(2,2.5,400))
  if np.ptp(y[hot]): continue
  r=LTMLE({"r":d},msm=model,n_folds=1,random_state=0,q_bounds=(-1,2000),
    outcome_learner=LinearRegression(),treatment_learner=LogisticRegression()).fit(
    pd.DataFrame(dict(A=a,V=v,W=w,Y=y)),outcome="Y",treatment=["A"],baseline=["V","W"],time_varying=[[]])
  e=r.estimates["msm_regimen[high]"]
  rows.append((e.supplies_inference,np.ptp(y[on])==0,np.ptp(y[hot])==0,
   e.supplies_inference and e.ci[0]<=7.5<=e.ci[1],np.ptp(y[on&(v==0)])==0))
 print(prob,len(rows),np.sum(rows,0),flush=True)
