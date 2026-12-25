import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.estimators import TMLE
from cleverly.sensitivity import omitted_variable as ov
from tests.studies import ovb_limit_plain as s
fr=s.draw("B5",2500,3)
lr=LogisticRegression(C=np.inf,max_iter=2000)
def go(fr,est,**k):
    r=TMLE(outcome_learner=lr,treatment_learner=lr,estimands=est,simultaneous=False,random_state=0,cross_fit=True,n_folds=5,**k).fit(fr,outcome="Y",treatment="A")
    r=r.single()
    for e in r.estimates if hasattr(r,'estimates') else []:
        try:
            b=ov.omitted_variable_bounds(r,e); v=ov.robustness_value(r,e)
            print(f"{e:22s} psi {r[e].psi:.6f} name={getattr(r[e],'name',None)!r} [{b.ci_lower:.8f},{b.ci_upper:.8f}] rva {b.robustness_value_ci} lic={b.limit_reading.licensed} est={r[e].support.label} {'' if b.limit_reading.licensed else b.limit_reading.sentence[:260]}")
        except Exception as x: print(e,type(x).__name__,str(x)[:120])
    return r
for est in (("ate","ey1","ey0"),("ey",),("ey","ate"),("ate","rr","or"),("ate","att","atc")):
    print("==",est)
    try: go(fr,est)
    except Exception as x: print(type(x).__name__,str(x)[:300])
f2=fr.assign(A=np.where(fr.A==1,"drug","ctrl")); print("== string arms")
for est,k in ((("ate","ey1","ey0"),{}),(("ey",),{}),(("ate",),dict(reference="drug"))):
    try: go(f2,est,**k)
    except Exception as x: print(est,type(x).__name__,str(x)[:300])
