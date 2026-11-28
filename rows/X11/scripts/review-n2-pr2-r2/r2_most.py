import warnings; warnings.simplefilter("ignore")
from cleverly.sensitivity import omitted_variable as ov
from tests.unit import test_learned_rule_bound_limits as T
from tests.unit import test_optimal_rule_sensitivity as tor
import inspect
print(inspect.signature(ov.sensitivity_elements))
cases = [("fold", T._fit("fold")), ("strata", tor.SETTING_PAIRS["strata"]()[1]), ("known_regimes", tor.SETTING_PAIRS["known_regimes"]()[1])]
for label, res in cases:
    for name in [n for n in res.estimates if n.startswith(("ey_learned", "ey_optimal", "ate_optimal"))]:
        el = ov.sensitivity_elements(res, name)
        if el.limit_refusal is not None: continue
        for cf in (0.03, 0.3):
            b = ov.omitted_variable_bounds(res, name, cf_y=cf, cf_d=cf)
            psi = res.estimates[name].psi
            S = (psi - b.lower) / el.max_bias
            for side, lim, pt in ((-1, b.ci_lower, b.lower), (1, b.ci_upper, b.upper)):
                scale, _ = ov._limit_scale(el, side)
                point_scale = ov._side_scale(el, side)
                shift = S * (scale - point_scale)
                dist = abs(lim - pt)
                print(f"{label:13s} {name[:40]:40s} cf={cf} side={side:+d} dist={dist:.4f} scale-part={shift:+.4f} share_from_se={(dist-shift)/dist:.2f}")
