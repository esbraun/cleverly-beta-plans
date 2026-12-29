import warnings,numpy as np,pandas as pd
from cleverly.longitudinal import LTMLE,SDR,IPSI,SequentialIPW,SequentialGComputation
from cleverly.interventions import Incremental
from cleverly.longitudinal.data import Repeated
from cleverly.riesz.longitudinal import RieszLTMLE
from sklearn.linear_model import LinearRegression,LogisticRegression
warnings.filterwarnings("ignore")
g=np.random.default_rng(345)
n=600
a,b=g.integers(2,size=(2,n))
f=pd.DataFrame(dict(A=a,B=b,W=g.normal(size=n),Y1=g.normal(10,1,n),Y2=5.))
for cls in [SequentialIPW,SequentialGComputation,RieszLTMLE,LTMLE,SDR,IPSI]:
 opt=dict(random_state=0)
 if cls not in (SequentialIPW,SequentialGComputation):
  opt.update(n_folds=2,q_bounds=(0,100),outcome_learner=LinearRegression(),treatment_learner=LogisticRegression())
 try:
  r=cls({"up":Incremental(2.)} if cls==IPSI else {"never":0},**opt).fit(f,outcome=Repeated(["Y1","Y2"]),treatment=["A","B"],baseline=["W"],time_varying=[[],[]])
  print(cls.__name__,[(t.horizon,e.inference,np.ptp(r.data.outcome_at(t.horizon)[next(s for s in t.steps if s.time==t.horizon).clever!=0])==0) for t,e in zip(r.fits.values(),r.estimates.values())])
 except Exception as e:print(cls.__name__,type(e).__name__)
