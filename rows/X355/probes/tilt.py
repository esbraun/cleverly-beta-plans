import proto2 as proto
proto.MODE='iter'
"""tilt first, then a policy that starts everyone untreated late; nobody does. IPSI, mean outcome and survival"""
import warnings; warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from policy_arm import *
from cleverly.interventions import Incremental,Stochastic
from cleverly.longitudinal import IPSI,LTMLE,DynamicRegimen
from sklearn.linear_model import LogisticRegression,LinearRegression
g=np.random.default_rng(0); n=1000; W=g.integers(0,2,n); A1=g.integers(0,2,n); A2=np.where(A1==1,g.integers(0,2,n),0); Y=(g.random(n)<.3)*1.
d=pd.DataFrame(dict(W=W,A1=A1,A2=A2,Y=Y))
late=Stochastic(lambda h:(lambda z:np.c_[1-z,z])(np.where(np.asarray(h["A1"])==0,.6,.5)),"late",density_kind="known")
class AltR(LinearRegression):
    def fit(self,x,y,sample_weight=None): self.p=np.average(y,weights=sample_weight); return self
    def predict(self,x): x=np.asarray(x); return np.where((x[:,-1]>0)&(x[:,-2]==0),.9,self.p)
class AltC(Const):
    def predict_proba(self,x): x=np.asarray(x); p=np.where((x[:,-1]>0)&(x[:,-2]==0),.9,.3) if x.shape[1]>2 else np.full(len(x),.3); return np.c_[1-p,p]
for ln in (Const(.3),AltC(.3)):
  try:
    r=IPSI({"q":DynamicRegimen("q",(Incremental(2.0),late))},outcome_learner=ln,pseudo_learner=LinearRegression(),treatment_learner=LogisticRegression(C=np.inf),n_folds=1,random_state=0,simultaneous=False).fit(d,outcome="Y",treatment=["A1","A2"],baseline=["W"],time_varying=[[],[]])
    print(type(ln).__name__,table(r))
  except Exception as e: print(type(e).__name__,str(e)[:500])

print([(a,round(float(u),3),round(float(u*n**.5),1)) for a,u,n in proto.LOG])
