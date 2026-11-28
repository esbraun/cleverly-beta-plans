import warnings; warnings.simplefilter("ignore")
import numpy as np
from tests.unit import _capability_sweep_support as s
from cleverly import OptimalRuleContrast, LearnedRuleContrast, LearnedRuleValue
from cleverly.interventions import NaturalCourse, Static
from cleverly.sensitivity._simulated_confounding_request import simulated_confounding_refusal
import cleverly.sensitivity._simulated_confounding_request as req
from cleverly.sensitivity import ConfounderStrengthGrid, simulated_confounding
r = s._learned_contrast_study(OptimalRuleContrast(against=(NaturalCourse(),)))
print("NC optimal:", list(r.estimates))
for est in r.estimates:
    ref = simulated_confounding_refusal(r, est)
    print("  ", est, "->", None if ref is None else (ref.reason, ref.condition[:140]))
try:
    out = simulated_confounding(r, estimand=list(r.estimates)[0], grid=ConfounderStrengthGrid(treatment=(0.0,0.1), outcome=(0.0,0.2)))
    print("ran", [c.estimate for c in out.cells])
except Exception as e:
    print("raised", type(e).__name__, str(e)[:300])
# learned rule frozen with strata
rl = s._optimal_rule.__wrapped__ if hasattr(s._optimal_rule,"__wrapped__") else None
from tests.unit import _learned_rule_support as L
r2 = L.fit(fit={"strata": ["W2"]}) if "fit" in L.fit.__code__.co_varnames else None
print("L.fit vars", L.fit.__code__.co_varnames[:10])
