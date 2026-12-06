import warnings, numpy as np, os
warnings.simplefilter("ignore")
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import ATE, CausalStudy, PointTreatment, load
from cleverly.estimators.serialize import dumps, loads
from cleverly.datasets import make_linear_ate
f, _ = make_linear_ate(n=1500, seed=3)
st = CausalStudy(f, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1","W2","W3","W4")))
base = dict(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(), q_bounds=(-20,20), random_state=5)
runs = {
 "default": {}, "keep": {"keep_learners": True}, "jobs4": {"n_jobs": 4},
 "mem": {"max_memory_bytes": 2_000_000},
}
out = {}
for k, kw in runs.items():
    try:
        r = st.identify(ATE()).estimate(**base, **kw); out[k] = r
        print(k, r.psi("ate"), r["ate"].std_error, len(dumps(r)), type(r.fitted_learners).__name__)
    except Exception as e:
        print(k, "ERR", type(e).__name__, str(e)[:300])
d = out["default"]
for k, r in out.items():
    print(k, "summary==default", str(r.summary()) == str(d.summary()), "frame==", r.to_frame().equals(d.to_frame()))
r = out["keep"]; r2 = loads(dumps(r)); print("keep roundtrip fitted_learners", type(r2.fitted_learners).__name__, r2.psi("ate") == r.psi("ate"))
