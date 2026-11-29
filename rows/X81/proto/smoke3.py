import time, warnings, sys
import numpy as np
warnings.simplefilter("ignore")
sys.path.insert(0, "/home/user/cleverly-tmle")
from tests.studies import canonical_adaptive_iptw as s
from cleverly.sensitivity import positivity as pos
pos_orig = pos.truncation_refusal
def patched(result, mechanism=None):
    if getattr(result, "fitted_method", None) == "adaptive_iptw":
        return None
    return pos_orig(result, mechanism)
pos.truncation_refusal = patched
fp = s.draw_frame("p", 3000, 3)
est = s._estimator(s.DEGREE["p"], treatment=s.laws.p_mechanism("correct", 3000), seed=3)
r = est.fit(fp, outcome="Y", treatment="A", covariates=list(s.laws.P_COLUMNS)).single()
t0=time.perf_counter()
try:
    curve = pos.truncation_curve(r)
    print("curve secs", round(time.perf_counter()-t0,2))
    print(curve[["bound","estimand","psi","is_fitted_bound","delta_from_fitted"]].to_string())
except Exception as e:
    import traceback; traceback.print_exc()
# fresh fit at 0.05
est2 = s._estimator(s.DEGREE["p"], treatment=s.laws.p_mechanism("correct", 3000), seed=3)
est2.g_bounds = (0.05, 0.95)
r2 = est2.fit(fp, outcome="Y", treatment="A", covariates=list(s.laws.P_COLUMNS)).single()
print("fresh fit at 0.05", {k: v.psi for k,v in r2.estimates.items()})
