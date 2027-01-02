"""Run with a checkout root on PYTHONPATH and the edited test file as argument."""
import hashlib
import pickle
import runpy
import sys
import warnings
import numpy as np
from cleverly.data import CausalData
from cleverly.estimators.serialize import dumps, loads
from tests.unit.test_drtmle_flexible import estimator, Means, PROBS, logit

frame = runpy.run_path(sys.argv[1])["support_frame"]
def digest(x):
    return hashlib.sha256(pickle.dumps(x, protocol=5)).hexdigest()

def profile(frame, event, arg):
    if event == "call" and frame.f_code.co_name == "fit":
        calls.append(type(frame.f_locals.get("self")).__name__)

for kind in ("plain", "strata", "cluster", "weighted", "zeros", "repeated", "missing", "guarded", "joint"):
    f = frame()
    options = {}
    settings = dict(estimands=("ey0",), max_outer=2)
    if kind == "strata":
        options["strata"] = ["site"]
    if kind == "cluster":
        f["unit"] = f.index // 4
        options["id"] = "unit"
    if kind == "weighted":
        f.weight = 1 + f.index % 3
    if kind == "zeros":
        f.loc[f.index % 5 == 0, "weight"] = 0
    if kind == "repeated":
        settings.update(cross_fit=True, repeats=2, n_folds=5, reduced_crossfit="pooled")
    if kind == "guarded":
        settings["reduced_outcome_learner"] = Means(3)
    if kind == "joint":
        settings.update(estimands=("ey0", "ey1", "ate"), n_bootstrap=3)
    if kind == "missing":
        f["delta"] = (f.index % 5 != 0).astype(float)
        f.loc[f.delta == 0, "Y"] = np.nan
        options["delta"] = "delta"
        settings.update(missingness_learner=logit())
    d = CausalData.from_frame(f, outcome="Y", treatment="A", covariates=["V","W","site"],
        weights="weight", treatment_probabilities=PROBS, mechanism_law="target", **options)
    calls = []
    with warnings.catch_warnings(record=True) as seen:
        warnings.simplefilter("always")
        s = estimator(**settings)
        sys.setprofile(profile)
        try:
            r = s.fit(d).single()
        finally:
            sys.setprofile(None)
        saved = loads(dumps(r))
        other = saved.estimator.retarget(d, saved.nuisance, estimands=("ey1",))[0]
        payload = (r.estimates, r.inference_status, r.split_plan.assignments, other,
                   [(w.category.__name__, str(w.message)) for w in seen], calls)
        print(kind, digest(payload), len(calls), len(seen), r.estimates["ey0"].support.label, r.inference_status, flush=True)
