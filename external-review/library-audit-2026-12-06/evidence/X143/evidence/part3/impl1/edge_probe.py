"""Edge inputs through the whole point covariate_balance: live vs frozen, values, warnings, errors."""
import copy, warnings, sys
import numpy as np
import tests.unit.test_balance_point_scale as t
from tests.unit.test_balance_point_scale import _bits, live, frozen

def fit(name):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return t._FITS[name]()

def setcov(res, f):
    r = copy.deepcopy(res)
    cov = r.data.covariates
    try:
        cov.setflags(write=True)
    except Exception:
        pass
    f(r.data, cov)
    return r

def run(mod, res, mode, **kw):
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter(mode)
        try:
            out = ("ok", _bits(mod.covariate_balance(res, **kw)))
        except Exception as e:
            out = ("err", type(e).__name__, str(e)[:80])
    cats = sorted({(x.category.__name__) for x in w})
    return out, cats, len(w)

cases = {}
base = {n: fit(n) for n in ("binary-ate", "3arm-att", "binary-atc", "direct")}
def zero_arm(d, cov):
    a = np.asarray(d.treatment, float)
    w = np.asarray(d.weights, float).copy(); w[a == a[np.isfinite(a)].max()] = 0.0
    object.__setattr__(d, "weights", w) if hasattr(d, "__dataclass_fields__") else setattr(d, "weights", w)
for n, res in base.items():
    cases[f"{n}/plain"] = res
    cases[f"{n}/const"] = setcov(res, lambda d, c: c.__setitem__((slice(None), 0), 2.5))
    cases[f"{n}/inf"] = setcov(res, lambda d, c: c.__setitem__((slice(0, 3), 1), np.inf))
    cases[f"{n}/nan"] = setcov(res, lambda d, c: c.__setitem__((slice(0, 7), 0), np.nan))
    cases[f"{n}/huge"] = setcov(res, lambda d, c: c.__setitem__((slice(None), 0), c[:, 0] * 1e153))
    try:
        cases[f"{n}/zeroarm"] = setcov(res, zero_arm)
    except Exception as e:
        print("zeroarm setup failed", n, e)
bad = 0
for key, res in cases.items():
    for kw in ({"draws": 0}, {"random_state": 1}):
        for mode in ("ignore", "always", "error"):
            a = run(live, res, mode, **kw); b = run(frozen, res, mode, **kw)
            same_val = a[0] == b[0]
            if not same_val or a[1] != b[1] or (mode == "always" and (a[2] == 0) != (b[2] == 0)):
                bad += 1
                print("DIFF", key, kw, mode, "values same" if same_val else ("live", a[0][:3] if a[0][0]=="err" else "ok", "frozen", b[0][:3] if b[0][0]=="err" else "ok"), "warn", a[1], a[2], "vs", b[1], b[2])
            elif mode == "always":
                print("same", key, kw, a[0][0], a[0][1] if a[0][0]=="err" else "", "warns", a[2], b[2])
print("differences:", bad)
