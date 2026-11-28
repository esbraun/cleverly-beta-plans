"""A fold norm of 0 (a fold rule equal to the comparator) leaves the limits unstored with no
refusal: the accessor raises the 'pragma: no cover' defect message."""
import sys, warnings
import numpy as np
warnings.simplefilter("ignore"); sys.path.insert(0, ".")
from cleverly.sensitivity import omitted_variable as ov
from cleverly.sensitivity._rule_bound import fold_norm_scale, fold_weights, combined_rule_regimes
from tests.unit import test_optimal_rule_sensitivity as tor
learned, optimal = tor._composition_pairs("reference")
rules = np.asarray(ov.fold_rules(optimal.repeats[0].nuisance))
print("share of rows each fold rule treats:", rules.mean(axis=0).round(3))
for fit, R in ((optimal, tor.REVERSED), (learned, tor._learned_name(tor.REVERSED)),
               (optimal, "ate_optimal_rule[learned rule vs always 1]")):
    if R not in fit.estimates:
        print(R, "not reported"); continue
    el = ov.sensitivity_elements(fit, R)
    print(R, "nu_limit", el.nu_limit, "limit_scale", el.limit_scale, "max_bias", el.max_bias)
    b = ov.omitted_variable_bounds(fit, R)
    for acc in ("ci_lower", "ci_upper", "robustness_value_ci"):
        try:
            getattr(b, acc)
            print("  ", acc, "ok")
        except Exception as e:
            print("  ", acc, type(e).__name__, getattr(getattr(e, "refusal", None), "reason", None), "|", str(e)[:160])
    rv = ov.robustness_value(fit, R)
    print("   rv limit_refusal:", rv.get("limit_refusal"))
    print("   bounds summary renders:", bool(b.summary()))
    print("   notes:", [n.code for n in b.summary().notes])

print("\n--- summary of the reversed learned contrast")
b = ov.omitted_variable_bounds(learned, tor._learned_name(tor.REVERSED))
print("robustness_value_ci:", b.robustness_value_ci, "limit_scale:", b.limit_scale)
print(b.summary())
