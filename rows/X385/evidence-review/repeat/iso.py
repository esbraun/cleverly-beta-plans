import numpy as np,pandas as pd,warnings
from cleverly.longitudinal import LTMLE,DynamicRegimen
from sklearn.linear_model import LogisticRegression
from sklearn.dummy import DummyRegressor
warnings.simplefilter("ignore")
d=DynamicRegimen("r",(lambda h:1.*(h["W"]>.75),),rule_kind="known")
cases=[]
for s in range(60):
 g=np.random.default_rng(s); n=240
 w=g.random(n); a=g.integers(2,size=n)
 y=g.binomial(1,.05+.7*w)
 z=np.where(y,np.nan,g.binomial(1,.02,n))
 u=np.where((y==1)|(z==1),np.nan,g.binomial(1,.3,n))
 r=LTMLE({"r":d},isotonic=True,random_state=0,n_folds=1,
  outcome_learner=LogisticRegression(),pseudo_learner=DummyRegressor(),
  treatment_learner=LogisticRegression()).fit(pd.DataFrame(dict(W=w,A=a,Y=y,Z=z,U=u)),
  outcome=["Y","Z","U"],treatment="A",baseline=["W"],time_varying=[[],[],[]],
  treatment_probabilities=np.full((n,1),.5))
 if not r.isotonic_moves: continue
 flags=[]
 for f in r.fits.values():
  m=f.steps[-1].clever!=0
  v=(y,z,u)[f.horizon-1]
  flags.append(any(np.ptp(v[m&(a==j)])==0 for j in (0,1)))
 if flags==[False,True,False] and all(e.supplies_inference for e in r.estimates.values()):
  cases.append(s)
  if len(cases)==1: print(s,r.isotonic_moves,flags,flush=True)
print(cases)
