import warnings
import numpy as np
from cleverly.estimators import CTMLE
from cleverly.estimators import _oat_stack as S
from cleverly.learners import ParametricMechanism, ParametricOutcome
from tests.studies import oat_per_arm_laws as laws
warnings.simplefilter("ignore")
frame, _ = laws.BINARY_ACTIVE.sample(1500, 11)
def est(**kw):
    return CTMLE(strategy="oat", oat_design="per_arm",
                outcome_learner=ParametricOutcome("arm_interactions", arm_columns=1),
                treatment_learner=ParametricMechanism(3), g_bounds=laws.G_BOUNDS, n_jobs=1, random_state=3, simultaneous=False, cross_fit=False, **kw)
r = est(estimands=("ey","ate")).fit(frame, outcome="Y", treatment="A", covariates=["W1","W2","W3"]).single()
print({k:v.inference for k,v in r.estimates.items()})
# force arm 1 failure
orig = S._arm_failure
def fail(stack, rconds, j):
    return "forced" if j == 1 else orig(stack, rconds, j)
S._arm_failure = fail
r = est(estimands=("ey","ate")).fit(frame, outcome="Y", treatment="A", covariates=["W1","W2","W3"]).single()
print({k:v.inference for k,v in r.estimates.items()})
r = est(estimands=("ey0","ey1","ate")).fit(frame, outcome="Y", treatment="A", covariates=["W1","W2","W3"]).single()
print({k:v.inference for k,v in r.estimates.items()})
# covariance/contrast on mixed
try:
    print(r.contrast(["ey1","ey0"], [1,-1]) if hasattr(r,"contrast") else None)
except Exception as e: print("contrast", type(e).__name__, str(e)[:200])
try:
    print(r.covariance(["ey0","ey1"]))
except Exception as e: print("cov", type(e).__name__, str(e)[:200])
