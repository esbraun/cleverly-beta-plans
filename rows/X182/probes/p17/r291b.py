import sys; sys.path.insert(0,'/tmp/claude-0/a3')
from common import *
import numpy as np, pandas as pd
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import AdaptiveIPTW
from cleverly.exceptions import DataWarning
rng = np.random.default_rng(105); n=120
w = rng.normal(size=n); a=(rng.random(n)<expit(0.8*w)).astype(float)
y = np.where(a==1.0,(rng.random(n)<0.6).astype(float),0.0)
fr = pd.DataFrame({"W":w,"A":a,"Y":y})
def mk(est): return AdaptiveIPTW(treatment_learner=LogisticRegression(C=100), reduced_outcome_learner=LogisticRegression(), cross_fit=False, simultaneous=False, random_state=0, estimands=est, g_bounds=(0.001,0.999))
for e in (["rr"],["or"],["paf"]):
    check("291 "+e[0], lambda e=e: mk(e).fit(fr, outcome="Y", treatment="A", covariates=["W"]), "DataError","invalid_declaration","range")
for e in (None, "all"):
    with warnings.catch_warnings(record=True) as wl:
        warnings.simplefilter("always")
        try:
            r = AdaptiveIPTW(treatment_learner=LogisticRegression(C=100), reduced_outcome_learner=LogisticRegression(), cross_fit=False, simultaneous=False, random_state=0, estimands=e, g_bounds=(0.001,0.999)).fit(fr, outcome="Y", treatment="A", covariates=["W"])
            print("291 estimands=",e,"-> no raise; DataWarning:", any(issubclass(x.category, DataWarning) for x in wl), "; keys", list(r.single().estimates)[:8] if hasattr(r,'single') else '')
        except Exception as ex: print("291 estimands=",e,"raised", type(ex).__name__, str(ex)[:200])
