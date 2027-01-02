"""Run against main, the review patch and the amended prototype. Pass --check on the last."""
import sys
from dataclasses import replace
import warnings
import numpy as np
from check import one
from cleverly.estimators._nuisance import UnfittedPropensity
from tests.unit.test_ctmle_derivative_support import ALL, PROCEDURE, SLUG, _fit

warnings.simplefilter("ignore")
verify = "--check" in sys.argv

def read(r, n, case, names=ALL, expected=(), **kw):
    try:
        out, steps = r.estimator.retarget(
            r.data, n, estimands=names, conditions=r.config.support_conditions, **kw
        )
    except Exception as exc:
        print(case, type(exc).__name__, str(exc)[:92])
        if verify:
            assert type(exc).__name__ == expected
        return
    print(case, [(k, e.support.label, round(e.psi, 7)) for k, e in out.items()])
    if verify:
        assert {k for k, e in out.items() if e.support.label == "supported"} == set(expected)
    return out, steps

r = _fit("stacked", ALL)
n = r.nuisance
a = n.folds.assignment
ok = ("ate",)
out, _ = read(r, n, "intact", expected=ok)
if verify:
    assert out["ate"].support == r["ate"].support
    np.testing.assert_allclose(out["ate"].ci, r["ate"].ci, rtol=1e-9)
plain = replace(n, treatment_partner=None, targeting_outcome=None)
out, _ = read(r, plain, "plain")
e = out["ate"]
print("plain interval", e.ci)
if verify:
    assert e.leverage is not None and PROCEDURE in e.support.reason
    assert SLUG not in e.support.evidence
    np.testing.assert_allclose(e.ci, [.08398, .17682], atol=5.1e-6)
g = UnfittedPropensity(np.full_like(n.propensity.values, np.nan), n.propensity.arms)
read(r, replace(n, propensity=g), "unfitted", expected="ValueError")
for key, labels, count, expected in [
    ("short", a[:-1], 5, ()), ("reverse", a[::-1], 5, ok),
    ("rename", 4-a, 5, ok), ("four", a%4, 4, "DataError")
]:
    folds = replace(n.folds, assignment=labels, n_folds=count)
    read(r, replace(n, folds=folds), key, expected=expected)
for names, expected in [(ok, ok), (ALL[::-1], ok), (("rr",), ()),
                        (("ate", "att"), ()), (("ate", "msm"), "CapabilityError")]:
    read(r, n, names, names, expected)
r = _fit("missing_outcome", ALL)
read(r, r.nuisance, "response", expected=ok)
bare = replace(r.nuisance, missingness=None)
read(r, bare, "removed")
read(r, bare, "override", expected=ok, missingness=r.nuisance.missingness)
for cap in (6, 10):
    r = one(1, n=2000, clusters=2000, n_folds=5, pt=.4,
            step_bound=.001, max_iter=cap, g_bounds=(.49, .51))
    out, steps = read(r, r.nuisance, cap, ok, () if cap == 6 else ok, g_bounds=(.01, .99))
    f = steps["mean"]
    print(cap, f.converged, f.n_iter, f.failure, out["ate"].ci)
    if verify:
        assert r.repeats[0].fluctuations["mean"].converged
        assert f.converged == (cap == 10)
        assert (f.n_iter, f.failure) == ((6, "max_iter_reached") if cap == 6 else (9, None))
