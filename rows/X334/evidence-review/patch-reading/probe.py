"""Three findings of the patch reading, on the installed library's own fixtures."""
import numpy as np
from cleverly.inference import Transform
from cleverly.inference.influence import _DROPPED_REASON
from cleverly.inference.results import median_derived, smooth_contrast
from tests.unit.test_hidden_flag import _two
from tests.unit.test_hidden_variance_refits import _point_fit

double = Transform("double", lambda x: 2 * x, lambda x: x / 2, lambda x: 2)
_, fit = _point_fit(1)
pair = ["ey_regime[rare]", "ey_regime[always 0]"]
print("major 1, scale: plain adds / transform gives the loss reason")
for scale in ("difference", "level"):
    kw = dict(n=400, scale=scale)
    plain = smooth_contrast(fit.estimates, lambda v: v[0] - v[1], pair, **kw)
    mapped = smooth_contrast(fit.estimates, lambda v: v[0] - v[1], pair, transform=double, **kw)
    print(" ", scale, bool(plain._added), _DROPPED_REASON in (mapped.support.reason or ""))
calls = []
def slope(v):
    calls.append(1)
    return np.array([1.0, -1.0])
smooth_contrast(fit.estimates, lambda v: v[0] - v[1], pair, n=400, gradient=slope, transform=double)
print("major 2, calls of the user's gradient:", len(calls))
draws = [{"e": _two(1.4)}, {"e": _two(1.2)}]
print("major 3, two splits, factors 1.4 and 1.2")
print("  splits flagged:", [bool(d["e"]._flag) for d in draws])
print("  plain median:", median_derived(draws, lambda d: d["e"]).support.label)
print("  transformed :", median_derived(draws, lambda d: d["e"], transform=double).support.label)
