import sys, warnings
import numpy as np
warnings.simplefilter("ignore")
from cleverly.sensitivity import omitted_variable as ov
from cleverly.sensitivity._rule_bound import fold_weights
from tests.unit import test_learned_rule_bound_limits as T
from tests.unit import test_optimal_rule_sensitivity as tor

print("== (a) stacked: stored fold weights vs W_v/W")
r = T._fit("stacked")
w = np.asarray(r.data.weights, float); folds = r.repeats[0].nuisance.folds
print(" stored", np.round(fold_weights(r, 0), 6))
print(" masses", np.round([w[np.asarray(t)].sum() / w.sum() for _, t in folds], 6))

print("== (b) exact_known scale vs point nu2_sup, both estimators")
_, kg = tor._pair("known_g")
for name in [n for n in kg.estimates if "optimal_rule" in n]:
    for est in ("plugin", "doubly_robust"):
        try:
            el = ov.sensitivity_elements(kg, name, nu2_estimator=est)
        except Exception as e:
            print(" ", name, est, "ERR", type(e).__name__, str(e)[:100]); continue
        print(" ", name, est, el.limit_scale, "nu2_upper", el.nu2_upper, "nu2_upper_limit", el.nu2_upper_limit)

print("== (c) floor effect at cf=0.1 and default; share of limit-to-range distance from z*se")
orig = ov._limit_scale
def unfloored(el, side):
    if el.max_bias_upper is not None and side * el.sup_side > 0.0:
        if el.max_bias_upper_limit is None:
            return el.max_bias_upper, None
        return el.max_bias_upper_limit, el.psi_max_bias_upper_limit
    if el.limit_scale is not None and el.max_bias_limit is not None:
        return el.max_bias_limit, el.psi_max_bias_limit
    return el.max_bias, el.psi_max_bias
cases = [("fold", T._fit("fold")), ("optimal", T._fit("optimal"))]
for key in ("strata", "known_regimes", "three_arms"):
    cases.append((key, tor.SETTING_PAIRS[key]()[1]))
for label, res in cases:
    for name in [n for n in res.estimates if n.startswith(("ey_learned", "ey_optimal", "ate_learned", "ate_optimal"))]:
        for cf in (0.03, 0.1, 0.3):
            try:
                ov._limit_scale = orig
                b = ov.omitted_variable_bounds(res, name, cf_y=cf, cf_d=cf)
                lo, up = b.ci_lower, b.ci_upper
                ov._limit_scale = unfloored
                bu = ov.omitted_variable_bounds(res, name, cf_y=cf, cf_d=cf)
                lou, upu = bu.ci_lower, bu.ci_upper
            except Exception as e:
                ov._limit_scale = orig
                print(" ", label, name, cf, "refused:", str(e)[:60]); break
            finally:
                ov._limit_scale = orig
            el = ov.sensitivity_elements(res, name)
            print(f"  {label:13s} {name[:44]:44s} cf={cf:<4} lower: point {b.lower:+.4f} lim {lo:+.4f} unfl {lou:+.4f} | upper: point {b.upper:+.4f} lim {up:+.4f} unfl {upu:+.4f}  scale={el.limit_scale}")
