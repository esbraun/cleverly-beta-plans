import warnings,numpy as np,pandas as pd
from cleverly.longitudinal import LTMLE,DynamicRegimen
from sklearn.linear_model import LogisticRegression,LinearRegression
warnings.simplefilter('ignore')
g=np.random.default_rng(385);n=800
a=g.integers(2,size=n);w=g.random(n);on=(a==1)&(w>.5)
x,z=g.choice(3,size=(2,n),p=[.8,.1,.1]);z[on&(z==1)]=2
d=DynamicRegimen("r",(lambda h:1.*(h["W"]>.5),),rule_kind="known")
for model in ["iterated_mean","hazard"]:
 for swap in [0,1]:
  f=pd.DataFrame(dict(A=a,W=w,R1=1.*(x==1),D1=1.*(x==2),R2=np.where(x,np.nan,z==1+swap),D2=np.where(x,np.nan,z==2-swap)))
  r=LTMLE({"r":d},n_folds=1,survival_model=model,random_state=0,outcome_learner=LogisticRegression(),treatment_learner=LogisticRegression(),pseudo_learner=LinearRegression() if model=="iterated_mean" else None).fit(f,treatment="A",baseline=["W"],outcome={"R":["R1","R2"],"D":["D1","D2"]},time_varying=[[],[]])
  print(model,swap,[e.inference for e in r.estimates.values()],[(c,np.ptp(f[c+"2"][on&(x==0)])) for c in "RD"],flush=True)
