import warnings; warnings.simplefilter("ignore")
import numpy as np
from tests.unit.test_learned_rule_optimal_compositions import _pairs
from tests.unit import _capability_sweep_support as s
import cleverly.sensitivity._simulated_confounding_common as C
from cleverly import OptimalRuleContrast
from cleverly.interventions import Static
lr, opt = _pairs("method_intermediate_0")
ok = s._learned_contrast_study(OptimalRuleContrast(against=(Static(1), Static(0))))
for name, r in [("lr_level", lr), ("opt_level", opt), ("opt_known", ok)]:
    key = r.parameter_keys[list(r.estimates)[0]]
    print("==", name, key, "functional.target", r.identified_effect.functional.target, "config.estimands", r.config.estimands)
    for fn, args in [("check_registered_target", (r, key, "learned_rule", "E")), ("check_replay_declaration", (r, key, "E")), ("check_only_declared_axis", (r, key, "learned_rule", "E")), ("point_study_or_refuse", (r, "E"))]:
        try:
            getattr(C, fn)(*args); print("  ", fn, "ok")
        except Exception as e:
            print("  ", fn, "FAIL", str(e)[:100])
    print("   estimator.interventions", getattr(r.estimator, "interventions", None), "functional.interventions", r.identified_effect.functional.interventions)
