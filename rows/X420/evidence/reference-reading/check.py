"""Run from either library root with its src and root on PYTHONPATH."""

from pathlib import Path

import cleverly
import numpy as np
from scipy.stats import norm, t

assert Path(cleverly.__file__).resolve() == Path("src/cleverly/__init__.py").resolve()
print("import checked", Path.cwd().name)

# Reconstruct _arms(1, 100), independently of the estimate and interval routines.
rng = np.random.default_rng(1)
rng.normal(size=100)
x = rng.normal(size=100) * np.sqrt(0.92 * 0.08)
y = rng.normal(size=100) * np.sqrt(0.4 * 0.6)
u = (x - x.mean()) - (y - y.mean())
q = u @ u
v = q / 9900
df = 2 * q**2 / np.sum((u**2 - q / 100) ** 2)
a = np.sum(u**3) / (6 * q**1.5)
z = norm.isf(0.025)
h = 0.5 * ((1 - 0.025**0.02) / z) ** 2
k = t.isf(0.025, df)
c = (2 * z * z + 1) * a
sides = np.array([-k + min(0, c), k + max(0, c)])
print("V H df a k c", v, h, df, a, k, c)
for count in (1, 2):
    print(count, 0.52 + sides * np.sqrt(v + count * h))

from cleverly.inference import Transform, interval_reference
from cleverly.inference.influence import median_estimates
from cleverly.inference.results import smooth_contrast, transform_estimate
from cleverly.sensitivity._limits import bound_limits
from tests.unit import test_policy_ratio_interval as tests

one, zero = tests._pair().components
e = smooth_contrast({"a": one, "b": zero}, lambda p: p[0] - p[1], ["a", "b"], n=100)
print("fit", e.variance, e._added, e.ci, e.skew_interval)
for opts in (
    {"psi": 0.52},
    {"psi": 0.33},
    {"std_error": 0.08},
    {"psi": 0.33, "std_error": 0.08},
):
    ref = interval_reference(e, **opts)
    expected = opts.get("psi", 0.52) + sides * np.sqrt(
        opts.get("std_error", np.sqrt(v)) ** 2 + h
    )
    assert ref == bound_limits(e, **opts)
    print(opts, ref.lower, ref.upper, "expected", expected)
    if hasattr(tests, "test_reference_of_a_contrast"):
        np.testing.assert_allclose([ref.lower, ref.upper], expected)

ratio = tests._ratio()
for p in (e, ratio, transform_estimate(e, Transform.log())):
    m = median_estimates([{"x": p} for _ in range(3)])["x"]
    print(
        "median",
        p.interval_scale,
        m.interval_scale,
        m._contrast,
        m._split_added,
        m.variance,
        m._added,
    )
    np.testing.assert_allclose(m.variance, p.variance + p._added)
    for item in (p, m):
        ref = interval_reference(item, psi=item.psi, std_error=np.sqrt(item.variance))
        print("replay", item.interval_scale, ref.std_error, item.std_error)
        if item is m or p is not e:
            np.testing.assert_allclose(ref.std_error, item.std_error)
    raw = interval_reference(m, std_error=np.sqrt(p.variance))
    print("median without H", raw.std_error, raw.lower, raw.upper, "own", m.ci)

from cleverly.plotting._core import estimate_interval

shown = estimate_interval(e)
np.testing.assert_allclose([shown.lower, shown.upper], e.ci)
print("plot", shown.lower, shown.upper)
print("complete SE as input", interval_reference(e, std_error=e.std_error).std_error)
m = median_estimates([{"x": e} for _ in range(3)])["x"]
attached = interval_reference(m, components=(one, zero))
np.testing.assert_allclose([m.variance, attached.std_error**2], [v + h, v + 2 * h])
assert m._contrast is None and m._split_added
print(
    "median plus arms",
    m.variance,
    attached.std_error**2,
    attached.lower,
    attached.upper,
)
if hasattr(tests, "test_reference_of_a_contrast"):
    import inspect

    source = inspect.getsource(interval_reference)
    line = 'changes["_contrast"] = None'
    assert source.count(line) == 1
    tests.test_reference_of_a_contrast()
    for condition in ("", "point == estimate.psi and std_error is None"):
        scope = vars(inspect.getmodule(interval_reference)).copy()
        exec(  # noqa: S102 - mutate the imported function only in this private namespace
            source.replace(line, "if " + condition + ": " + line if condition else ""),
            scope,
        )
        tests.interval_reference = scope["interval_reference"]
        try:
            tests.test_reference_of_a_contrast()
        except AssertionError:
            assert not condition
            print("deleted test failed")
        else:
            assert condition
            print(condition, "test passed")
        moved = tests.interval_reference(e, psi=0.33, std_error=0.08)
        print("mutant moved", moved.lower, moved.upper)
    tests.interval_reference = interval_reference
print("checks complete")
