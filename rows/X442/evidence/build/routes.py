"""Exercise zero-weight routes on a deterministic grid."""
import warnings
import numpy as np
from cleverly.data import CausalData
from cleverly.estimators.serialize import dumps, loads
from tests.unit.test_drtmle_flexible import estimator, PROBS, logit
import runpy, sys
support_frame = runpy.run_path(sys.argv[1])["support_frame"]

warnings.simplefilter("ignore")
def run(option):
    f = support_frame()
    f.loc[f.A == 1, "weight"] = 0
    kw = {}
    config = dict(estimands=("ey0",), missingness_learner=logit(), n_bootstrap=3)
    if "strata" in option:
        kw["strata"] = ["site"]
    if "cluster" in option:
        f["unit"] = f.index // 4
        kw["id"] = "unit"
    if "repeat" in option:
        config.update(cross_fit=True, n_folds=5, repeats=2, reduced_crossfit="pooled")
    if "weight" in option:
        f.weight *= 1 + (f.index % 5)/10
    if "missing" in option:
        f["delta"] = (f.index % 5 != 0).astype(float)
        f.loc[f.delta == 0, "Y"] = np.nan
        kw["delta"] = "delta"
    d = CausalData.from_frame(f, outcome="Y", treatment="A", covariates=["V","W","site"],
        weights="weight", treatment_probabilities=PROBS, mechanism_law="target", **kw)
    s = estimator(**config)
    r = s.fit(d).single()
    saved = loads(dumps(r))
    e = saved.estimates["ey0"]
    assert e.psi == r.estimates["ey0"].psi
    print(option, "fit and load", e.psi, e.support.label, r.inference_status)
    for name, call in [
        ("retarget", lambda: np.median([saved.estimator.retarget(d, draw.nuisance, estimands=("ey0",))[0]["ey0"].psi for draw in saved.repeats]).item()),
        ("refit", lambda: saved.estimator.refit(d).estimates["ey0"].psi),
        ("bootstrap", lambda: s._bootstrap_point_estimates(d, None, ("ey0",))["ey0"][0]),
    ]:
        try:
            value = call()
            print(name, value, value == e.psi)
        except Exception as exc:
            print(name, type(exc).__name__, str(exc)[:200])

for option in ["plain", "strata", "cluster", "weight", "repeat", "strata cluster weight repeat", "missing", "missing strata cluster weight repeat"]:
    try:
        run(option)
    except Exception as exc:
        print(option, type(exc).__name__, str(exc)[:200])
