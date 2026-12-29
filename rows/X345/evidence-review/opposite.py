import warnings,numpy as np,pandas as pd
from cleverly.longitudinal import LTMLE,DynamicRegimen
from cleverly.interventions import Stochastic
from cleverly.longitudinal.sequential import constant_nodes
from sklearn.linear_model import LinearRegression,LogisticRegression
warnings.filterwarnings("ignore")
g=np.random.default_rng(34)
for m in [4,6,20]:
 n=200+m
 a=np.arange(n)>=200
 f=pd.DataFrame(dict(W=g.normal(size=n),A=a.astype(int),Y=a.astype(float)))
 def plan(q,s):
  return DynamicRegimen(s,(Stochastic(lambda h:np.tile([1-q,q],(n,1)),s,density_kind="known"),))
 r=LTMLE({"a":plan(.4,"a"),"b":plan(.5,"b")},reference="a",outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),random_state=0,n_folds=1).fit(f,outcome="Y",treatment=["A"],baseline=["W"],time_varying=[[]])
 print(m,constant_nodes(r.fits["a"]),[(e.inference,round(e.psi,5)) for e in r.estimates.values()])
