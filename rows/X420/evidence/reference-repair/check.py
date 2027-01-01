"""Run from the library root. Only the test module sees the two mutations."""

import inspect
from collections.abc import Callable
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pytest
from scipy.stats import norm, t

import cleverly
from cleverly.inference import influence, interval_reference
from cleverly.inference.influence import median_estimates
from cleverly.inference.results import smooth_contrast
from tests.unit import test_policy_ratio_interval as tests

assert Path(cleverly.__file__).resolve() == Path("src/cleverly/__init__.py").resolve()
print("import checked")

# Independently reconstruct the 100-row difference, its hidden cells and skew correction.
rng = np.random.default_rng(1)
rng.normal(size=100)
u = rng.normal(size=100) * np.sqrt(0.0736) - rng.normal(size=100) * np.sqrt(0.24)
u -= u.mean()
q = u @ u
v = q / 9900
z = norm.isf(0.025)
h = 2 * (0.5 * (1 - 0.025 ** (1 / 50)) / z) ** 2
df = 2 * q**2 / np.sum((u**2 - q / 100) ** 2)
critical = t.isf(0.025, df)
shift = (2 * z**2 + 1) * np.sum(u**3) / (6 * q**1.5)
sides = np.array([-critical + shift, critical])
print("V, H, t, shift", v, h, critical, shift)
pair = tests._pair()
a, b = pair.components
contrast = smooth_contrast({"a": a, "b": b}, lambda p: p[0] - p[1], ["a", "b"], n=100)
bare = replace(pair, components=None)
assert bare._added == 0
for label, item in (("bare", bare), ("pair", pair), ("contrast", contrast)):
    for se in (None, 0.08):
        ref = interval_reference(item, components=(a, b), std_error=se)
        variance = (v if se is None else se**2) + h
        np.testing.assert_allclose(ref.std_error**2, variance)
        np.testing.assert_allclose([ref.lower, ref.upper], 0.52 + sides * np.sqrt(variance))
        print(label, se, ref.std_error**2, ref.lower, ref.upper)

# Change the second policy's mass from 1/2 to 3/4. The new records imply H/4.
other = replace(b, _record=tests._record(np.arange(100) % 2, np.zeros(100), 0.75))
for label, item, addition in (("bare", bare, h / 4), ("fitted skew", contrast, h)):
    ref = interval_reference(item, components=(a, other))
    np.testing.assert_allclose(ref.std_error**2, v + addition)
    print(label, "changed arms, addition", ref.std_error**2 - v)

m = median_estimates([{"x": contrast} for _ in range(3)])["x"]
assert m._split_added and m._contrast is None
np.testing.assert_allclose(m.variance, v + h)
print("median", m.variance, m.ci)
ratio = tests._ratio()
pooled = median_estimates([{"x": ratio} for _ in range(3)])["x"]
log_se = np.sqrt(ratio.variance + ratio._added)
read = interval_reference(pooled, std_error=log_se)
np.testing.assert_allclose([read.lower, read.upper], pooled.ci)
print("median ratio", log_se, read.lower, read.upper)


def mutate(old: str, new: str, test: Callable[[], None]) -> None:
    test()
    source = inspect.getsource(interval_reference)
    assert source.count(old) == 1
    scope = vars(influence).copy()
    exec(source.replace(old, new), scope)
    with patch.object(tests, "interval_reference", scope["interval_reference"]):
        if test is tests.test_reference_of_a_contrast:
            bad = tests.interval_reference(contrast, psi=0.33, std_error=0.08)
            with pytest.raises(AssertionError):
                test()
        else:
            bad = tests.interval_reference(m, components=(a, b))
            np.testing.assert_allclose(bad.std_error**2, v + 2 * h)
            with pytest.raises(pytest.fail.Exception, match="DID NOT RAISE"):
                test()
        print(test.__name__, "passed, mutant failed", bad.lower, bad.upper)


mutate(
    'changes["_contrast"] = None',
    'if point == estimate.psi and std_error is None: changes["_contrast"] = None',
    tests.test_reference_of_a_contrast,
)
mutate(
    "if components is not None and estimate._split_added:",
    "if False:",
    tests.test_reference_of_a_median_with_pooled_variance,
)
print("checks complete")
