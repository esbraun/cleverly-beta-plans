import warnings
import numpy as np
from cleverly.estimators import CTMLE
from cleverly.learners import ParametricMechanism, ParametricOutcome
from tests.studies import oat_per_arm_laws as laws
def base(ac=1, **o):
    s = dict(strategy="oat", outcome_learner=ParametricOutcome(arm_columns=ac), treatment_learner=ParametricMechanism(),
             simultaneous=False, estimands=("ate",), g_bounds=laws.G_BOUNDS, random_state=0)
    s.update(o); return s
f, _ = laws.BINARY_ACTIVE.sample(1500, 3); f["S"] = (f["W2"] > 0).astype(int)
f3, _ = laws.THREE_ARM_ACTIVE.sample(1500, 3)
cases = {
 "strata_insample": (base(), f, dict(strata=["S"]), ["W1","W2","W3","S"]),
 "strata_cf": (base(cross_fit=True, n_folds=5), f, dict(strata=["S"]), ["W1","W2","W3","S"]),
 "three_arm_insample": (base(2), f3, {}, ["W1","W2","W3"]),
 "three_arm_cf": (base(2, cross_fit=True, n_folds=5), f3, {}, ["W1","W2","W3"]),
 "three_arm_cf_rep3": (base(2, cross_fit=True, n_folds=5, repeats=3), f3, {}, ["W1","W2","W3"]),
}
for name, (opts, frame, kw, cov) in cases.items():
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            r = CTMLE(**opts).fit(frame, outcome="Y", treatment="A", covariates=cov, **kw).single()
        print(f"{name:22s} OK {sorted({e.inference for e in r.estimates.values()})} stack={'stack' in r.nuisance.diagnostics}")
    except Exception as e:
        print(f"{name:22s} {type(e).__name__}: {str(e)[:160]}")
