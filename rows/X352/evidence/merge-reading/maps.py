"""Exercise the two joins. Run from each tree with its own imports."""
from pathlib import Path
from dataclasses import replace
import cleverly
import numpy as np

assert Path(cleverly.__file__).resolve() == Path("src/cleverly/__init__.py").resolve()
tree = Path.cwd().name
print("verified", tree, flush=True)
from cleverly.inference.delta import Transform
from cleverly.inference.cluster_jackknife import JackknifeCovariance
from cleverly.inference.influence import make_estimate, median_estimates
from cleverly.inference.results import smooth_contrast, transform_estimate as map_to
from cleverly.estimators.serialize import dumps, loads
from cleverly.exceptions import CapabilityError

log, logit = Transform.log(), Transform.logit()
codes = np.repeat(np.arange(10), 2)
jk = JackknifeCovariance(("a",), np.full((1, 1), np.nan), np.zeros((10, 1)),
                         np.arange(10), ((3, "failed"),))
bad = make_estimate("a", .25, np.arange(20.) - 9.5, n=20, rule_widened=False,
                    cluster=codes, jackknife=jk, jackknife_gradient=np.ones(1),
                    jackknife_failed=(3,), inference="jackknife_refit_plugin")
try:
    map_to(bad, log)
except ValueError:
    pass
else:
    raise AssertionError("needs codes")
for tr in (log, logit):
    z = map_to(bad, tr, cluster=codes)
    assert z.jackknife.failures == jk.failures
    assert z.inference == bad.inference and not z.supplies_inference
    np.testing.assert_array_equal(z.jackknife.gradient, [tr.slope(.25)])
print("failed jackknife and missing codes OK")

if tree != "main":
    from tests.unit.test_hidden_variance_refits import _point_fit
    for repeats in (1, 3):
        _, fit = _point_fit(repeats)
        names = ["ey_regime[rare]", "ey_regime[always 0]"]
        fn = lambda x: 0.4 + x[0] - 0.5*x[1]
        grad = lambda x: np.array([1., -.5])
        for tr in (log, logit):
            q = fit.contrast(fn, names, gradient=grad, transform=tr)
            saved = loads(dumps(fit)).contrast(fn, names, gradient=grad, transform=tr)
            assert q.ci == saved.ci and q.variance == saved.variance
            e = fit.contrast(fn, names, gradient=grad)
            m = map_to(e, tr)
            slope = tr.slope(e.psi)
            if repeats == 1:
                np.testing.assert_allclose(q.ci, m.ci, rtol=1e-13)
                assert m._contrast == e._contrast.mapped(slope)
                assert m.skew_interval and m._added > 0
            else:
                assert q._split_added and q._contrast is None and q.reads_skew_t
                assert m.variance == e.variance * slope**2
            print("policy", repeats, tr.name, "public", q.variance_source, q.reads_skew_t,
                  "late", e._split_added, m._split_added, m.reads_skew_t)
        if repeats == 1:
            active = replace(e, skew_interval=True, _contrast=replace(e._contrast, exact=1.))
            med = median_estimates([{"x": active} for _ in range(3)])["x"]
            assert med._split_added and med._split_withheld
            post = map_to(med, log)
            assert post.variance == med.variance * log.slope(med.psi)**2
            print("late positive median", med.variance_source, med._withheld_tilt,
                  "becomes", post.variance_source, post._withheld_tilt)
            first = map_to(e, log)
            twice = map_to(first, logit)
            once = map_to(e, logit)
            print("raw double call variance quotient", twice.variance / once.variance,
                  "expected extra factor", log.slope(e.psi)**2)
            np.testing.assert_allclose(twice.variance / once.variance, log.slope(e.psi)**2)

if tree != "x352":
    from tests.unit import test_longitudinal_incidence_total as inc
    from tests.unit import test_coefficient_bound as cb
    f = cb.weighted(cb.LTMLE, 5)
    e = f["msm_regimen[diff]"]
    neg = Transform("minus", lambda v: -2*v, lambda v: -v/2, lambda v: -2.)
    m = map_to(e, neg, cluster=f.data.cluster)
    for attr in ("omitted_curve", "first_order_curve", "influence_curve"):
        np.testing.assert_array_equal(getattr(m, attr), -2 * getattr(e, attr))
    np.testing.assert_array_equal(m.omission_centring, e.omission_centring)
    assert (m.bound_ratio, m.omission_reach, m.inference) == (e.bound_ratio, e.omission_reach, e.inference)
    print("coefficient signed slopes OK")
    r = inc.fit(inc.panel(), hazard=True)
    keys = inc.names()
    for obj in (r, loads(dumps(r))):
        a, b = [obj[k] for k in keys]
        top = map_to(a, logit)
        second = smooth_contrast(dict(a=top, b=b), np.sum, ["a", "b"], n=a.n,
                                 gradient=np.ones_like, transform=log)
        total = inc.total(obj)
        direct = obj.contrast(np.sum, keys, gradient=np.ones_like, scale="level", transform=log)
        late = map_to(total, log)
        for x in (second, direct, late):
            inc.withheld(x)
            assert x._incidence == total._incidence and not x._added and not x._flag
        assert direct.plugin_interval == late.plugin_interval
        print("withheld", direct.plugin_interval, "skew", direct.reads_skew_t if tree == "tmle" else direct._takes_skew(),
              "contrast", getattr(direct, "_contrast", None))
        print("nested reported curve maximum error", max(abs(second.influence_curve - direct.influence_curve)))
    for tr in (log, logit):
        q = obj.contrast(np.sum, inc.names(h=1), gradient=np.ones_like, transform=tr)
        assert q.supplies_inference and q._incidence
        print("earlier horizon", tr.name, q.ci, q._added, q.reads_skew_t if tree == "tmle" else q._takes_skew())
print("done")
