import time, warnings, sys
import numpy as np
warnings.simplefilter("ignore")
sys.path.insert(0, "/home/user/cleverly-tmle")
from tests.studies import canonical_adaptive_iptw as s
from cleverly.estimators import iptw as mod
orig = mod.settings_refusal
def patched(setting):
    return orig(lambda name: 1 if name == "repeats" else setting(name))
mod.settings_refusal = patched
f = s.draw_frame("pd", 2000, 3)
t0=time.perf_counter()
est = s._estimator(s.DEGREE["pd"], seed=3, repeats=5)
r = est.fit(f, outcome="Y", treatment="A", covariates=list(s.laws.P_COLUMNS),
            treatment_probabilities=s.known_mechanism("pd", f)).single()
print("repeats=5 known", round(time.perf_counter()-t0,2), "s")
for k in ("ey0","ey1","ate"):
    e=r.estimates[k]; print(k, round(e.psi,5), round(e.std_error,5), [round(x.psi[k],5) for x in r.repeats] if hasattr(r.repeats[0],'psi') else None)
print(r.inference_status, type(r.extra.get("adaptive_iptw")).__name__)
# estimated mech repeats
t0=time.perf_counter()
est = s._estimator(s.DEGREE["p"], treatment=s.laws.p_mechanism("correct", 3000), seed=3, repeats=5)
fp = s.draw_frame("p", 3000, 3)
r2 = est.fit(fp, outcome="Y", treatment="A", covariates=list(s.laws.P_COLUMNS)).single()
print("repeats=5 estimated p n=3000", round(time.perf_counter()-t0,2), "s", {k: round(v.psi,4) for k,v in r2.estimates.items()}, r2.inference_status)
