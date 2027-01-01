"""Orthogonal centered coordinates, no random draws."""
from check import np, replace
from cleverly.inference import make_estimate
from cleverly.inference.results import linear_functional
from cleverly.inference.delta import implied_correlation

u = np.tile([1., -1., 1., -1.], 10)
v = np.tile([1., 1., -1., -1.], 10)
for r in (.29, .3, .31):
    arms = {k: replace(make_estimate(k, p, ic, n=40, scale="level", rule_widened=False),
                       bounds=(0., 1.)) for k, p, ic in
            (("a", .4, u), ("b", .2, r*u + np.sqrt(1-r*r)*v))}
    for d in (1., 7., 1/7, 365.25, .1, 3., 60., *range(2, 41)):
        z = linear_functional(arms, {"a": d, "b": -d}, n=40, name="z", scale="difference")
        rho = implied_correlation(z.variance/d**2, *(a.variance for a in arms.values()))
        print(r, d, rho, z.interval_scale, np.array(z.plugin_interval)/d)

# Decision-only experiment on these centered independent rows.
# Keep the patch's physical variance, margins, limits and test inversion.
from cleverly.inference.influence import ParameterEstimate
from unittest.mock import patch
import inspect
from textwrap import dedent

original = ParameterEstimate._mover_arms
source = dedent(inspect.getsource(original))
before = "self._default_variance() / self._unit**2"
assert source.count(before) == 1
after = "self._default_variance() if self._unit == 1 else unit_variance(arms)"
def unit_variance(pair):
    return linear_functional(dict(enumerate(pair)), {0: 1., 1: -1.}, n=40,
                             name="unit", scale="difference")._default_variance()
scope = dict(original.__globals__, unit_variance=unit_variance)
exec(source.replace(before, after), scope)
with patch.object(ParameterEstimate, "_mover_arms", scope["_mover_arms"]):
    for r in (.29, .3, .31):
        arms = {k: replace(make_estimate(k, p, ic, n=40, scale="level", rule_widened=False),
                           bounds=(0., 1.)) for k, p, ic in
                (("a", .4, u), ("b", .2, r*u + np.sqrt(1-r*r)*v))}
        for d in (1., 7., 1/7, 365.25, .1, 3., 60., *range(2, 41)):
            z = linear_functional(arms, {"a": d, "b": -d}, n=40, name="z", scale="difference")
            if d == 1:
                reference = z
            assert z.interval_scale == reference.interval_scale
            np.testing.assert_allclose(np.array(z.plugin_interval)/d, reference.plugin_interval,
                                       rtol=2e-12, atol=2e-14)
print("unscaled decision passed")
