import warnings,sys,numpy as np,pandas as pd
warnings.filterwarnings("ignore")
from sklearn.linear_model import LinearRegression as Lin, LogisticRegression as Log
import cleverly as c
rng=np.random.default_rng(3);n=1500
W=rng.normal(size=n);V=rng.binomial(1,.5,n);A=rng.binomial(1,.5,n)
for kind in ("cost","yesno"):
    Y=np.where(A==1,rng.gamma(2,2.5,n) if kind=="cost" else rng.binomial(1,.4,n),0.)
    d=pd.DataFrame(dict(W=W,V=V,A=A,Y=Y,s=.3*W+rng.normal(size=n)))
    st=c.CausalStudy(d,design=c.PointTreatment(outcome="Y",treatment="A",adjustment=["W","V"]))
    kw=dict(outcome_learner=Lin() if kind=="cost" else Log(),treatment_learner=Log(),random_state=1)
    if kind=="cost": kw["q_bounds"]=(0,100)
    try:
        r=st.identify(c.ATE()).targeting_curve("s",computed_from=["W"],score_kind="external",**kw) if False else st.identify(c.ConditionalContrast(c.bases.Modifiers(["V"]),model=c.bases.Linear(["V"]))).targeting_curve("s",computed_from=["W","V"],score_kind="external",**kw)
        t=r.to_frame() if hasattr(r,"to_frame") else r.estimates
        t=r.estimates if isinstance(getattr(r,"estimates",None),pd.DataFrame) else t
        print(kind,r.status if hasattr(r,"status") else "");print(t[["quantity","q","estimate","std_error","lower","upper","status"]].iloc[[0,1,-3,-2,-1]].to_string())
    except Exception as x: print(kind,type(x).__name__,str(x)[:400])
