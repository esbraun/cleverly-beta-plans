import os; os.environ["X345"]="1"
import warnings,numpy as np,pandas as pd; warnings.filterwarnings("ignore")
from sklearn.linear_model import LinearRegression as Lin, LogisticRegression as Log
from cleverly.estimators import TMLE
import cleverly.targets as T
rng=np.random.default_rng(5); n=1500
W=rng.normal(size=n);A=rng.binomial(1,1/(1+np.exp(-.3*W)))
names=[t for t in (getattr(T,"available",None) or (lambda:[]))()] if hasattr(T,"available") else None
for kind in ("yesno","cost"):
    y=rng.binomial(1,.4,n) if kind=="yesno" else rng.gamma(2,2.5,n)
    d=pd.DataFrame(dict(W=W,A=A,Y=np.where(A==1,y,0. if kind=="yesno" else 5.)))
    k=dict(outcome_learner=Log() if kind=="yesno" else Lin(),treatment_learner=Log(),random_state=1,simultaneous=False)
    if kind=="cost": k["q_bounds"]=(0,100)
    for est in (("ate",),("ey0","ey1"),("att",),("atc",),("ey_obs",),("par",),("paf",),("natural_course",)):
        try: r=TMLE(estimands=est,**k).fit(d,outcome="Y",treatment="A",covariates=["W"]).single(); print(kind,est,{q:e.inference for q,e in r.estimates.items()})
        except Exception as x: print(kind,est,type(x).__name__,str(x)[:160])
