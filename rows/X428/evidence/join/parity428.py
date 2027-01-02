import warnings, hashlib
import numpy as np
from unittest.mock import patch
from tests.unit.test_attributable_mar_stack import _estimator,_frame
from tests.unit.test_adaptive_iptw_truncation import _natural_course,make_missing_outcome_binary
from cleverly.inference import _hidden as h
from cleverly.inference.results import smooth_contrast
from cleverly.sensitivity.missingness import missingness_tilt
from contextlib import nullcontext

def record(name,x):
    def binary(v):
        return None if v is None else float(v).hex()
    print(name,x.name,x.support.label,x.support.reason,x.inference,x.interval_scale,
          *(binary(v) for v in [x.psi,x.variance,x.plugin_std_error,*x.plugin_interval,x.pvalue if x.supplies_inference else None,x.stamped_df,x.acceleration]),
          hashlib.sha256(x.influence_curve.tobytes()).hexdigest())
def check(route):
    with warnings.catch_warnings(record=True) as ws:
        warnings.simplefilter("always")
        frame=_frame(n=800)
        frame["Z"]=np.arange(len(frame))//4
        frame["U"]=np.arange(len(frame))
        frame["wt"]=1+frame.W2
        names=("ey_obs","ey0","ey1","ate","rr","or","par","paf")
        if route=="adaptive":
            f=_natural_course(make_missing_outcome_binary(400,seed=4)[0],("ey_obs","ey0","par","paf"))
        else:
            kw={}
            if route in ("group","off","continuous","tilt"):
                kw["id"]="Z"
            if route=="unique": kw["id"]="U"
            if route=="weights": kw["weights"]="wt"
            if route=="strata": kw["strata"]="W2"
            if route in ("complete","fold","continuous"):
                frame=frame.dropna().reset_index(drop=True)
            if route=="continuous":
                frame.Y=frame.Y+.01*frame.W1
                names=("ey0","ey1","ate","par","paf")
            if route=="fold": names=("ey0","ey_obs","par","paf")
            if route=="tilt": names=("ey_obs","ey0","par","paf")
            estimator=_estimator(names,cross_fit=route in ("repeat","fold","pooled"),cv_evaluation=route=="fold",repeats=3 if route=="repeat" else 1)
            if route=="continuous":
                from sklearn.linear_model import LinearRegression
                from cleverly.estimators import TMLE
                from sklearn.linear_model import LogisticRegression
                estimator=TMLE(outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),cross_fit=False,estimands=names,simultaneous=False,random_state=11)
            with patch.object(h,"_cluster_bound",return_value=0.) if route=="off" and hasattr(h,"_cluster_bound") else nullcontext():
                f=estimator.fit(frame,outcome="Y",treatment="A",covariates=["W1","W2"],delta="Delta" if frame.Y.isna().any() else None,**kw).single()
            if route=="group":
                x=smooth_contrast(f.estimates,lambda v:v[0]-v[1],["ey_obs","ey0"],n=len(frame),cluster=f.data.cluster)
                record("lambda",x)
            if route=="tilt":
                print(missingness_tilt(f,[-1.,1.]).to_frame().to_csv(index=False))
        for k,x in f.estimates.items():
            if route in ("group","tilt") and k in ("par","paf"): continue
            record(route,x)
        for w in ws: print(route,w.category.__name__,str(w.message))
for route in "complete mar weights strata pooled repeat fold unique adaptive group off tilt continuous".split():
    try: check(route)
    except ValueError as e: print(route,"refused",type(e).__name__,str(e))
