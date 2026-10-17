"""Non-admitted per-arm fits with the parametric learners: main vs X58b1 outcome."""
import warnings, sys
import numpy as np
from cleverly.estimators import CTMLE
from cleverly.learners import ParametricMechanism, ParametricOutcome
from tests.studies import oat_per_arm_laws as laws

def base(**o):
    s = dict(strategy="oat", outcome_learner=ParametricOutcome(), treatment_learner=ParametricMechanism(),
             simultaneous=False, estimands=("ey0","ey1","ate"), g_bounds=laws.G_BOUNDS, random_state=0)
    s.update(o); return s

f, _ = laws.BINARY_ACTIVE.sample(1500, 3)
fw, _ = laws.BINARY_WEIGHTED.sample(1500, 3)
f3, _ = laws.THREE_ARM_ACTIVE.sample(1500, 3)
fm = f.copy(); rng = np.random.default_rng(1); miss = rng.random(len(fm)) < 0.1
fm["D"] = (~miss).astype(int); fm.loc[miss, "Y"] = np.nan
fc = f.copy(); fc["cid"] = np.arange(len(fc)) // 5
fs = f.copy(); fs["S"] = (fs["W2"] > 0).astype(int)
cases = {
 "weights_insample": (base(), fw, dict(weights="wt")),
 "weights_cf": (base(cross_fit=True, n_folds=5), fw, dict(weights="wt")),
 "weights_cf_rep3": (base(cross_fit=True, n_folds=5, repeats=3), fw, dict(weights="wt")),
 "missing_y_insample": (base(), fm, dict(delta="D")),
 "missing_y_cf": (base(cross_fit=True, n_folds=5), fm, dict(delta="D")),
 "cluster_cf": (base(cross_fit=True, n_folds=5), fc, dict(id="cid")),
 "three_arm_insample": (base(estimands=("ate",)), f3, {}),
 "three_arm_cf": (base(cross_fit=True, n_folds=5, estimands=("ate",)), f3, {}),
 "three_arm_cf_rep3": (base(cross_fit=True, n_folds=5, repeats=3, estimands=("ate",)), f3, {}),
 "strata_cf": (base(cross_fit=True, n_folds=5), fs, dict(strata=["S"])),
 "cf_v2": (base(cross_fit=True, n_folds=2), f, {}),
 "cf_v10_rep3_default_band": (base(cross_fit=True, n_folds=10, repeats=3, simultaneous=True), f, {}),
 "cf_rep3_default_band": (base(cross_fit=True, n_folds=5, repeats=3, simultaneous=True), f, {}),
 "target_weights_cf": (base(cross_fit=True, n_folds=5, target_weights=True), fw, dict(weights="wt")),
}
for name, (opts, frame, kw) in cases.items():
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            r = CTMLE(**opts).fit(frame, outcome="Y", treatment="A", covariates=["W1","W2","W3"], **kw).single()
        st = sorted({e.inference for e in r.estimates.values()})
        print(f"{name:28s} OK {st}")
    except Exception as e:
        print(f"{name:28s} {type(e).__name__}: {str(e)[:150]}")
