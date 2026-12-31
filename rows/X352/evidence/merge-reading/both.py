"""Check precedence with both records, including a deliberately positive bound."""
from dataclasses import replace
from pathlib import Path
import warnings
import cleverly
import numpy as np
assert Path(cleverly.__file__).resolve() == Path("src/cleverly/__init__.py").resolve()
print("verified", Path.cwd().name)
from cleverly.inference.results import transform_estimate, smooth_contrast
from cleverly.inference.delta import Transform
from cleverly.estimators.serialize import dumps, loads
from tests.unit import test_longitudinal_incidence_total as inc

warnings.simplefilter("ignore")
r = inc.fit(inc.panel(), hazard=True)
names = [inc.names()[0], inc.names("ctl")[0]]
fn = lambda x: .6*x[0] + .4*x[1]
grad = lambda x: np.array([.6, .4])
for fit in [r, loads(dumps(r))]:
    e = fit.contrast(fn, names, gradient=grad)
    assert e.supplies_inference and e._contrast and len(e._incidence) == 2
    assert [v.value for v in e._incidence] == [.6, .4]
    for tr in [Transform.log(), Transform.logit()]:
        direct = fit.contrast(fn, names, gradient=grad, transform=tr)
        mapped = transform_estimate(e, tr)
        assert mapped._incidence == direct._incidence == e._incidence
        np.testing.assert_array_equal(mapped.influence_curve, direct.influence_curve)
        np.testing.assert_allclose(mapped.ci, direct.ci, rtol=1e-13)
        print("both", tr.name, mapped.ci, "bound", mapped._contrast.bound)
        hot = replace(e, _contrast=replace(e._contrast, bound=0.04))
        armed = transform_estimate(hot, tr)
        assert armed._added == 0.04*tr.slope(e.psi)**2 and armed._incidence == e._incidence
        muted = replace(armed, inference="constant_node_plugin")
        assert not muted._added and not muted._flag and not muted.supplies_inference
        assert muted._incidence == armed._incidence
        # When the only incidence varies, the missing terminal movement can dominate.
        assert replace(muted, inference=e.inference)._added == armed._added
        print("positive control", armed._added, "after refusal", muted._added)
for opts in [dict(repeats=3, n_folds=5), dict(id="cl")]:
    fit = inc.fit(inc.panel(150), **opts)
    for obj in [fit, loads(dumps(fit))]:
        q = obj.contrast(np.sum, inc.names(), gradient=np.ones_like, transform=Transform.log())
        inc.withheld(q)
        assert not q._added and not q._flag
        print(opts, q.inference, len(q._incidence), "leaves")
print("done")
