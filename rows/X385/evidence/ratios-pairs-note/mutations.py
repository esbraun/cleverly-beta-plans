"""Run both controls in memory, leaving the library checkout untouched."""

from inspect import getsource
from pathlib import Path
from struct import pack
from tempfile import TemporaryDirectory
from traceback import extract_tb
from unittest.mock import patch

from cleverly import inference
from cleverly.inference import _hidden
from cleverly.inference.delta import reference_quantile
from cleverly.inference.results import smooth_contrast, transform_estimate
from tests.unit import test_level_bound as tests


def caught(test, *args):
    try:
        test(*args)
    except AssertionError as exc:
        line = extract_tb(exc.__traceback__)[-1]
        assert line.name == test.__name__
        print(test.__name__, "caught at", line.line)
    else:
        raise AssertionError("mutation survived")


original = inference.median_estimates
source = getsource(original)
needle = "restored = [part for part in parts if part._restored]"
assert source.count(needle) == 1
ns = original.__globals__.copy()
exec(  # noqa: S102 - substitute one condition in the checked-out function only.
    "from __future__ import annotations\n"
    + source.replace(
        needle,
        "restored = parts if all(p._adaptive_checked and p._restored for p in parts) else []",
    ),
    ns,
)


def compare_median(draws):
    current = original(draws)
    previous = ns["median_estimates"](draws)
    name = next(k for k in current if k.startswith("ate"))

    def fields(item):
        return pack(
            "<6d", item.psi, item.variance, item._added, item.std_error, *item.ci
        )

    assert fields(current[name]) == fields(previous[name])

    def later(items):
        e = items[name]
        transformed = transform_estimate(e, inference.Transform.log())
        ratio = smooth_contrast(
            items,
            lambda v: v[0] / v[1],
            [name, "ey_regime[never]"],
            n=e.n,
            scale="ratio",
        )
        return transformed.supplies_inference, ratio.supplies_inference

    assert later(previous) == (True, True) and later(current) == (False, False)
    print(
        "restored first",
        draws[0][name]._restored,
        "median fields identical, transform and ratio",
        later(previous),
        "to",
        later(current),
    )
    return current


with TemporaryDirectory() as tmp:
    with patch.object(inference, "median_estimates", compare_median):
        tests.test_mixed_adaptive_median(Path(tmp))
    with patch.object(inference, "median_estimates", ns["median_estimates"]):
        caught(tests.test_mixed_adaptive_median, Path(tmp))

price = _hidden.hidden_variance


def maximum(one, zero, alpha, *, level_counts):
    # In this example exactly one early group pays, and there is one full level.
    [(mask, full)] = _hidden._full_levels(one, zero, alpha, (1.0, -1.0), level_counts)
    assert mask.sum() == 1
    old = price(one, zero, alpha)
    actual = price(one, zero, alpha, level_counts=level_counts)
    scale = 8 * reference_quantile(alpha)
    print(
        "current, union, maximum",
        round(actual**0.5 * scale, 8),
        4.875,
        round(max(old, full) ** 0.5 * scale, 8),
    )
    return max(old, full)


tests.test_early_group_and_last_level_overlap()
with patch.object(_hidden, "hidden_variance", maximum):
    caught(tests.test_early_group_and_last_level_overlap)
