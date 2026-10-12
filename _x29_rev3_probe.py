# X29 rev 3 probe: what main 287a1fb5 does with per-arm OAT and strata or missing data.
# Run from the cleverly-tmle clone: PYTHONPATH=. .venv/bin/python <this file>
import numpy as np, warnings
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.datasets import make_missing_outcome
from cleverly.estimators import CTMLE
from tests.studies.oat_per_arm_laws import cubic_logit_learner
warnings.simplefilter("ignore")
frame, _ = make_missing_outcome(n=600, seed=4)
rng=np.random.default_rng(0)
frame["S"]=rng.integers(0,3,len(frame))
print(frame.columns.tolist())
def fit(cf, roles, est=("ate","ey1","ey0")):
    try:
        r=CTMLE(strategy="oat",outcome_learner=LinearRegression(),treatment_learner=cubic_logit_learner(),
            missingness_learner=LogisticRegression(max_iter=1000),cross_fit=cf,simultaneous=False,random_state=0,estimands=est
            ).fit(frame,outcome="Y",treatment="A",**roles).single()
        return f"OK status={r.inference_status} est={np.round(np.asarray(r.estimate),4)}"
    except Exception as e:
        return f"{type(e).__name__}: {str(e)[:300]}"
fy=frame.copy()
print("strata complete in-sample:", fit(False,{"strata":"S"}) if False else "")
# complete-outcome frame for strata
full=frame.copy(); full["Y"]=full["Y"].fillna(0)
frame_bak=frame
frame=full
print("strata, complete, insample:", fit(False,{"strata":"S"}))
print("strata, complete, cf:", fit(True,{"strata":"S"}))
frame=frame_bak
print("delta insample:", fit(False,{"delta":"Delta"}))
print("delta cf:", fit(True,{"delta":"Delta"}))
print("delta insample ey_obs:", fit(False,{"delta":"Delta"},("ey_obs",)))
print("delta+strata insample:", fit(False,{"delta":"Delta","strata":"S"}))
f2=frame.copy(); f2["DA"]=(rng.random(len(f2))<0.9).astype(int); f2.loc[f2.DA==0,"A"]=np.nan
frame=f2
print("treatment_delta insample:", fit(False,{"delta":"Delta","treatment_delta":"DA"}))
