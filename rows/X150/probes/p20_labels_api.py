"""C5 label checks and C7 global-state checks."""
import warnings, numpy as np
from sklearn.linear_model import LogisticRegression
from catboost import CatBoostClassifier
from cleverly import CausalStudy, PointTreatment, ATE, ATT, RiskRatio, TMLEMethod, Targeting, ModelSpec
from _law import *
LR=lambda: LogisticRegression(max_iter=1000)
CB=lambda: CatBoostClassifier(iterations=50,depth=3,verbose=0,allow_writing_files=False,random_seed=0,thread_count=2)
df=draw(1500,61)
def lab(name,est,dk={},ql=None,gl=None,**kw):
    st=CausalStudy(df,design=PointTreatment(outcome="Y",treatment="A",adjustment=COV,**dk))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r=st.identify(est).estimate(outcome_learner=ql or LR(),treatment_learner=gl or LR(),random_state=1,**kw)
    f=r.to_frame()
    for _,row in f.iterrows():
        e=r[row.estimand]
        print(f"{name:40s} {row.estimand:6s} {row.support:12s} {str(getattr(e.support,'reason',''))[:110]}")
    s=r.summary(); exp_note=("experimental" in s)
    if exp_note != (f.support=="experimental").any(): print("   SUMMARY/LABEL MISMATCH")
    return r
lab("default cross-fit LR",ATE(reference=0))
lab("in-sample LR",ATE(reference=0),cross_fit=False)
lab("cross-fit CatBoost",ATE(reference=0),ql=CB(),gl=CB())
lab("in-sample CatBoost (B2: adaptive in sample)",ATE(reference=0),ql=CB(),gl=CB(),cross_fit=False)
lab("outcome_by_arm ATE",ATE(reference=0),method=TMLEMethod(models=ModelSpec(outcome_by_arm=True)))
lab("outcome_by_arm ATT (doc: experimental)",ATT(reference=0),method=TMLEMethod(models=ModelSpec(outcome_by_arm=True)))
lab("treatment_adjustment ATE",ATE(reference=0),dk=dict(treatment_adjustment=("w0","w2","w4")))
lab("treatment_adjustment ATT (doc: experimental)",ATT(reference=0),dk=dict(treatment_adjustment=("w0","w2","w4")))
lab("scaled_var + step_bound (doc: experimental)",ATE(reference=0),method=TMLEMethod(targeting=Targeting(stopping="scaled_var",step_bound=0.05)))
lab("scaled_var (T52)",ATE(reference=0),method=TMLEMethod(targeting=Targeting(stopping="scaled_var")))
lab("one_step (doc?)",ATE(reference=0),method=TMLEMethod(targeting=Targeting(algorithm="one_step")))
lab("target_weights",ATE(reference=0),method=TMLEMethod(targeting=Targeting(target_weights=True)))
lab("screen_treatment",ATE(reference=0),method=TMLEMethod(models=ModelSpec(screen_treatment=True)))
lab("g_bounds (0.05,0.95)",ATE(reference=0),g_bounds=(0.05,0.95))
# C7: global state
import matplotlib; import threadpoolctl
st0=np.random.get_state()[1][:5].copy(); filt0=list(warnings.filters); pools0=threadpoolctl.threadpool_info()
r=lab("global-state run",ATE(reference=0))
print("numpy global RNG unchanged:", (np.random.get_state()[1][:5]==st0).all())
print("warnings filters unchanged:", list(warnings.filters)==filt0, len(warnings.filters), len(filt0))
print("threadpools unchanged:", [(p['internal_api'],p['num_threads']) for p in threadpoolctl.threadpool_info()]==[(p['internal_api'],p['num_threads']) for p in pools0])
