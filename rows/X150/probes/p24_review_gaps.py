"""Findings-review gaps: frame mutation under options; g_bounds='auto' values (means and ATT) exact;
a fit with step_bound or iterate='best' under the default rule (support key)."""
import warnings, numpy as np, pandas as pd
warnings.filterwarnings("ignore")
from sklearn.linear_model import LogisticRegression
from cleverly import CausalStudy, PointTreatment, ATE, ATT, TMLEMethod, ModelSpec
from _law import *
LR=lambda: LogisticRegression(max_iter=1000)
df=draw(2000,91); df["wt"]=np.random.default_rng(2).uniform(0.5,2,len(df)); df["cl"]=np.arange(len(df))//4; df["S"]=(df.w1>0).astype(int)
snap=df.copy(deep=True)
for dk,kw in [({},{}),(dict(weights="wt"),{}),(dict(cluster="cl"),{}),(dict(strata=("S",)),{}),({},dict(method=TMLEMethod(models=ModelSpec(outcome_by_arm=True))))]:
    adj=COV+(("S",) if "strata" in dk else ())
    CausalStudy(df,design=PointTreatment(outcome="Y",treatment="A",adjustment=adj,**dk)).identify(ATE(reference=0)).estimate(outcome_learner=LR(),treatment_learner=LR(),random_state=1,**kw)
    print("frame unchanged after",dk or kw, df.equals(snap) and list(df.columns)==list(snap.columns))
st=CausalStudy(df,design=PointTreatment(outcome="Y",treatment="A",adjustment=COV))
n=len(df); want=5/(np.sqrt(n)*np.log(n))
for est,w in [(ATE(reference=0),want),(ATT(reference=0),0.025)]:
    r=st.identify(est).estimate(outcome_learner=OracleQ(),treatment_learner=OracleG(),random_state=1,cross_fit=False)
    line=[l for l in r.summary().splitlines() if "limits" in l.lower()]
    print(type(est).__name__,"auto lower want",round(w,5),"summary:",line[0].split("limits:")[-1].strip() if line else None)
