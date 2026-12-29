import numpy as np,pandas as pd,warnings
from functools import lru_cache
from cleverly.longitudinal import LTMLE,DynamicRegimen
from cleverly.interventions import Stochastic
from sklearn.linear_model import LinearRegression,LogisticRegression
from cleverly.inference.node_variance import hazard_bound
from dataclasses import replace
warnings.filterwarnings("ignore")
g=np.random.default_rng(408)
m=400
q=.85
a=np.repeat([0,1],m)
w=np.tile(np.arange(m)==0,2).astype(int)
rule=DynamicRegimen("mix",(Stochastic(lambda h:np.tile([1-q,q],(len(h["W"]),1)),"mix",density_kind="known"),))
b=hazard_bound(m,.05)
@lru_cache(None)
def check(k,z,size):
 y=np.zeros(len(w))
 y[0]=z
 y[1:k+1]=1
 f=pd.DataFrame(dict(A=a,W=w,Y=y,wt=1+(size-1)*w))
 r=LTMLE({"mix":rule},outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),random_state=0,n_folds=1).fit(f,outcome="Y",treatment=["A"],baseline=["W"],weights="wt",time_varying=[[]])
 e=r.estimate
 t=r.fits["mix"].steps[0]
 c=(t.clever*r.data.weights)[m:]/len(w)
 truth=.5*(1-q)+q*(.5*size+.001*(m-1))/(size+m-1)
 def covers(v):
  l,h=replace(e,variance=e.variance+v*sum(c*c)).plugin_interval
  return l<=truth<=h
 return e.supplies_inference,covers(0),covers(b*(1-b)),covers(.25)
flat=(g.binomial(1,.5,6000)+g.binomial(m-1,.001,6000))==0
x=g.binomial(m-1,.5,sum(flat))
z=g.binomial(1,.5,sum(flat))
for size in [1,40]:
 r=np.array([check(k,u,size) for k,u in zip(x,z)])
 p=r[r[:,0],1:]
 print(size,len(r),len(p),np.round(p.mean(0),4),np.round(p.std(0)/np.sqrt(len(p)),4))
