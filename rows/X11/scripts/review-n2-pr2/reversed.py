"""Why the reversed optimal contrast stores no limits."""
import sys, warnings
warnings.simplefilter("ignore"); sys.path.insert(0, ".")
from cleverly.sensitivity import omitted_variable as ov
from tests.unit import test_optimal_rule_sensitivity as tor
_, optimal = tor._composition_pairs("reference")
print([n for n in optimal.estimates])
for R in [n for n in optimal.estimates if "optimal_rule" in n]:
    el = ov.sensitivity_elements(optimal, R)
    print(R, "| scale", el.limit_scale, "| refusal", el.limit_refusal and el.limit_refusal.key,
          "| mb_limit", el.max_bias_limit, "| psi_mb_limit None?", el.psi_max_bias_limit is None,
          "| mbu_limit", el.max_bias_upper_limit, "| psi_mbu None?", el.psi_max_bias_upper_limit is None,
          "| nu_limit", el.nu_limit, "| has", ov._has_limits(el))
    b = ov.omitted_variable_bounds(optimal, R, cf_y=0.05, cf_d=0.04, rho=0.9)
    print("   stored limit_refusal:", b.limit_refusal and (b.limit_refusal.key, b.limit_refusal.text[:150]))
    try:
        print("   ci", b.ci_lower, b.ci_upper)
    except Exception as e:
        print("   ci ERR", e)
