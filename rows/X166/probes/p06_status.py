"""X166 p06: inference status and label by learner (C5): GLM, an adaptive learner on a read
model, on an unread model; std_error/ci access; weights_estimated."""
import sys, os, warnings
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from _common import frame, fit, attempt

data, _ = frame(1500, 0)
rfc = lambda: RandomForestClassifier(n_estimators=30, min_samples_leaf=20, random_state=0)
rfr = lambda: RandomForestRegressor(n_estimators=30, min_samples_leaf=20, random_state=0)
cases = {
    "gcomp": [("GLM", {}), ("adaptive outcome", {"outcome_learner": rfc(), "pseudo_learner": rfr()}), ("adaptive pseudo", {"pseudo_learner": rfr()}),
              ("adaptive treatment only", {"treatment_learner": rfc()})],
    "ipw": [("GLM", {}), ("adaptive treatment", {"treatment_learner": rfc()}), ("adaptive censoring", {"censoring_learner": rfc()})],
    "gformula": [("GLM", {}), ("adaptive outcome", {"outcome_learner": rfc()}), ("adaptive treatment (unread, static)", {"treatment_learner": rfc()})],
}
for kind, rows in cases.items():
    for label, kw in rows:
        r, w = attempt(f"{kind} {label}", lambda: fit(kind, data, est_kw=kw))
        if isinstance(r, Exception):
            continue
        f = r.to_frame()
        est = next(iter(r.estimates.values()))
        status = est.inference
        se = f["std_err"].to_numpy(dtype=float) if "std_err" in f else ("no std_err column: " + ",".join(f.columns))
        try:
            s = est.std_error
            access = f"std_error ok ({s:.4f})"
        except Exception as e:
            access = f"std_error raises {type(e).__name__}"
        pse = est.plugin_std_error
        print(f"{kind:9s} {label:36s} status={status} support={f['support'].iloc[0]} se={se if isinstance(se, str) else np.round(se,4)} {access} plugin_se={pse}")
