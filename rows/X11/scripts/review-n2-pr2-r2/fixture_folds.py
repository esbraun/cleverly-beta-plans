import warnings; warnings.simplefilter("ignore")
import numpy as np
from cleverly.sensitivity import omitted_variable as ov
from cleverly.sensitivity import _rule_bound as rb
from tests.unit import test_optimal_rule_sensitivity as tor
cap = []
orig = ov.fold_norm_scale
def spy(scores, tests, weights, omega, stacked):
    out = orig(scores, tests, weights, omega, stacked)
    cap.append(out[2]); return out
ov.fold_norm_scale = spy
low = []
for key in tor.SETTING_PAIRS:
    try:
        pair = tor.SETTING_PAIRS[key]()
    except Exception as e:
        print(key, "ERR", e); continue
    for res in pair:
        for name in [n for n in res.estimates if n.startswith(("ey_learned", "ey_optimal", "ate_learned", "ate_optimal"))]:
            cap.clear()
            try: el = ov.sensitivity_elements(res, name)
            except Exception as e: print(key, name, "ERR", str(e)[:80]); continue
            for nu2 in cap:
                m = float(np.min(nu2))
                low.append(m)
                if m < 0.2: print(f"{key:14s} {name:50s} min fold nu2={m:.4f} refusal={getattr(el.limit_refusal,'key',None)}")
print("n parameters x splits:", len(low), "smallest min fold nu2 among those above floor:", min([x for x in low if x >= rb.FOLD_NORM_FLOOR], default=None))
