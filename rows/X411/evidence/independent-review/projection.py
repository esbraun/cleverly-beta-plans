import numpy as np, warnings, pandas as pd
from cleverly.longitudinal import SDR
from cleverly.msm import MSM
from sklearn.linear_model import LogisticRegression, LinearRegression
warnings.filterwarnings("ignore")
def design(label,horizon,frame):
 return np.column_stack((np.ones(len(frame)),np.full(len(frame),float(label=="a"))))
for i in range(100):
 r=np.random.default_rng([382,i]); n=600
 W=r.integers(0,2,n); A=(r.random(n)<.5).astype(int)
 y=r.random(n)<.2; y2=y|(r.random(n)<np.where(A,.01,.2))
 if y2[(A==1)&~y].any():continue
 d=pd.DataFrame(dict(W=W,A=A,Y1=y*1.,Y2=y2*1.))
 for m in (None,MSM(design=design,terms=("intercept","a"),design_kind="known")):
  f=SDR({"a":1,"b":0},reference=None if m else "b",msm=m,simultaneous=False,n_folds=1,random_state=0,outcome_learner=LogisticRegression(),treatment_learner=LogisticRegression(),pseudo_learner=LinearRegression(),horizons=[2]).fit(d,outcome=["Y1","Y2"],treatment="A",baseline=["W"])
  print(i,[(k,e.psi,e.inference,e.ci if e.supplies_inference else None,e.support.label) for k,e in f.estimates.items()],flush=True)
 break
