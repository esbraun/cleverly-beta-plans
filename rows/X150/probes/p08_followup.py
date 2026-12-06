import warnings, numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly import CausalStudy, PointTreatment, ATE, RiskRatio
from _law import *
LR=lambda: LogisticRegression(max_iter=2000)
base=draw(1500,7)
def go(d,est=ATE(reference=0),cov=COV,**kw):
    st=CausalStudy(d,design=PointTreatment(outcome="Y",treatment="A",adjustment=tuple(cov)))
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        r=st.identify(est).estimate(outcome_learner=LR(),treatment_learner=LR(),random_state=1,**kw)
    print("warnings:",[str(x.message)[:150] for x in w])
    return r
d=base.copy(); d.loc[d.A==1,"Y"]=1.0
r=go(d); print(r.to_frame().T); print(r.summary())
