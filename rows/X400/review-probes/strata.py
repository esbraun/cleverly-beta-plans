"""X394 independent review: a stratum clash in AdaptiveIPTW is silent. Run in cleverly-tmle with PYTHONPATH=."""
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from cleverly.estimators import TMLE, AdaptiveIPTW
from cleverly.interventions import Static
from sklearn.linear_model import LinearRegression, LogisticRegression
r=np.random.default_rng(3); n=600
x=r.normal(size=n); s=r.integers(0,2,n); a=r.integers(0,2,n); y=(x+a+s+r.normal(size=n)>1).astype(int)
f=pd.DataFrame(dict(y=y,x=x,S=s,a=a))
for cls in (AdaptiveIPTW,):
    for lab in ("b","a][S=1"):
        kw=dict(outcome_learner=LogisticRegression()) if cls is TMLE else dict(reduced_outcome_learner=LinearRegression())
        try:
            q=cls(interventions=[Static(1,name="a"),Static(0,name=lab)],estimands=("ey_regime",),treatment_learner=LogisticRegression(),cross_fit=False,random_state=1,simultaneous=False,**kw).fit(f,outcome="y",treatment="a",covariates=["x","S"],strata=["S"]).single()
            print(cls.__name__,repr(lab),len(q.estimates),{k:round(e.psi,4) for k,e in q.estimates.items()})
        except Exception as e: print(cls.__name__,repr(lab),type(e).__name__,str(e)[:170])
