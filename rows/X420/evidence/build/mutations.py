import inspect

import pytest
from cleverly.inference import influence, results
from tests.unit import test_constant_level as c
from tests.unit import test_policy_ratio_interval as t

plain = t.test_transform_refuses_a_plain_median
pooled = [
    plain,
    t.test_complete_transform,
    t.test_transform_refuses_a_withheld_tilt,
    c.test_level_pair_median,
]
for fn, old, new, tests in [
    (results.transform_estimate, "if estimate._pooled:", "if False:", pooled),
    (
        results.transform_estimate,
        "if estimate.transform is not None:",
        "if False:",
        [t.test_transform_refuses_log_then_logit],
    ),
    (
        results.transform_estimate,
        "if estimate._pooled:",
        "if estimate._split_added is not None:",
        [plain],
    ),
    (influence.median_estimates, "_pooled=True", "_pooled=False", pooled),
]:
    source = inspect.getsource(fn)
    assert source.count(old) == 1
    space = {}
    exec(  # noqa: S102 - mutate a local function in memory
        "from __future__ import annotations\n" + source.replace(old, new),
        fn.__globals__,
        space,
    )
    original = fn.__code__
    try:
        fn.__code__ = space[fn.__name__].__code__
        for test in tests:
            with pytest.raises(pytest.fail.Exception, match="DID NOT RAISE"):
                test()
            print(old, new, test.__name__, "failed as expected")
    finally:
        fn.__code__ = original
    for test in tests:
        test()
        print("restored", test.__name__, "passed")
