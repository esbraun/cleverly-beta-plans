import warnings, numpy as np
from sklearn.linear_model import LogisticRegression
from cleverly import CausalStudy, PointTreatment, ATE
from _law import *
LR=lambda: LogisticRegression(max_iter=2000)
base=draw(1500,7)
def go(name,d):
    st=CausalStudy(d,design=PointTreatment(outcome="Y",treatment="A",adjustment=COV))
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        r=st.identify(ATE(reference=0)).estimate(outcome_learner=LR(),treatment_learner=LR(),random_state=1)
    print("=====",name, "n_warn",len(w),[str(x.message)[:120] for x in w][:3])
    s=r.summary(); print(s[s.find("Warnings"):][:1500] if "Warnings" in s or "Notes" in s else s[-600:])
    print(r.to_frame()[["estimand","psi","ci_lower","ci_upper","support","support_reason"]].to_string()[:600])
d=base.copy(); d["A"]=(d.w0>0).astype(int); go("perfect separation",d)
d=base.copy(); d["A"]=0; d.loc[d.index[:4],"A"]=1; go("4 treated",d)
