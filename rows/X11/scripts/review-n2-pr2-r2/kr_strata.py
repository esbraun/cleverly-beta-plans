import warnings; warnings.simplefilter("ignore")
import numpy as np
from cleverly.sensitivity import omitted_variable as ov
from tests.unit import test_optimal_rule_sensitivity as tor
pair = tor.SETTING_PAIRS["known_regimes_strata"]()
res = pair[1]
rules = np.asarray(ov.fold_rules(res.repeats[0].nuisance)); print("fold rule treat shares", rules.mean(0).round(3))
for name in [n for n in res.estimates if "vs always 1" in n]:
    el = ov.sensitivity_elements(res, name)
    print(name, "nu2", el.nu2, "max_bias", el.max_bias, "limit_scale", el.limit_scale, "nu_limit", el.nu_limit, "refusal", getattr(el.limit_refusal, "key", None))
    b = ov.omitted_variable_bounds(res, name)
    for acc in ("ci_lower", "ci_upper", "robustness_value_ci"):
        try: print("  ", acc, getattr(b, acc))
        except Exception as e: print("  ", acc, "refused:", str(e)[:140])
    rv = ov.robustness_value(res, name)
    print("   rv:", {k: (str(v)[:90]) for k, v in rv.items() if k in ("limit_refusal", "rule_limits", "rv", "rv_ci")})
    s = str(b.summary()); print("   'none below 1' in summary:", "none below 1" in s)
print("=====")
name = "ate_optimal_rule[learned rule vs always 1]"
el = ov.sensitivity_elements(res, name)
print("max_bias_upper", el.max_bias_upper, "max_bias_upper_limit", el.max_bias_upper_limit, "sup_side", el.sup_side)
print(ov.omitted_variable_bounds(res, name).summary())
