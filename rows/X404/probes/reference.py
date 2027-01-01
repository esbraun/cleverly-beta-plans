"""Check shared-row addition and pooled refusal on both patched sources."""
from tests.unit.test_correlated_contrast_interval import _pair
from cleverly.inference import interval_reference
from cleverly.inference.influence import median_estimates
from cleverly.inference.results import linear_functional

arms = dict(enumerate(_pair(seed=40491988).components))
for d in (1., 7.):
    x = linear_functional(arms, {0: d, 1: -d}, n=100, name="x", scale="difference")
    assert x._added > 0 and x._contrast is not None
    r = interval_reference(x, psi=.33*d, std_error=.08*d)
    m = median_estimates([{"x": x} for _ in range(3)])["x"]
    try:
        interval_reference(m, components=x.components)
        blocked = False
    except ValueError as exc:
        assert "components" in str(exc)
        blocked = True
    print(d, x._added/d**2, (r.std_error/d)**2-.08**2,
          r.lower/d, r.upper/d, blocked)
