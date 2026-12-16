"""Search for a column scale where frozen warns and live does not (or the reverse)."""
import copy, warnings
import numpy as np
import tests.unit.test_balance_point_scale as t
from tests.unit.test_balance_point_scale import _bits, live, frozen
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    res = t._FITS["binary-ate"]()
cov0 = np.array(res.data.covariates[:, 0], copy=True)
sd = np.sqrt(np.mean((cov0 - cov0.mean())**2))
def count(mod, r):
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        out = mod.covariate_balance(r, draws=0)
    return len(w), out
found = 0
for e in np.linspace(150.0, 154.5, 200):
    r = copy.deepcopy(res)
    c = r.data.covariates
    c.setflags(write=True)
    c[:, 0] = (cov0 - cov0.mean()) / sd * 10.0**e
    a, ta = count(live, r); b, tb = count(frozen, r)
    assert _bits(ta) == _bits(tb)
    if (a == 0) != (b == 0):
        found += 1
        print(f"exp {e:.3f}: live warns {a}, frozen warns {b}")
print("found", found)
