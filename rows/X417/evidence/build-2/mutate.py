"""Run from the project with the edited tests. Mutations last for one test."""

import inspect
import runpy
from unittest.mock import patch
from cleverly import _model_scope as scope
from cleverly.longitudinal import estimator

tests = runpy.run_path("tests/unit/test_constant_level.py")
original = scope._row_support
for old, new, name, args in [
    ("max(1e-6, tol)", "tol", "single_precision_lines", ()),
    ("max(1e-9,", "max(1e-6,", "rare_claims", (0,)),
    ("mask, scale)", "mask)", "part_scale", (0, 1e-15)),
]:
    if name == "part_scale":
        module = estimator
        key = "_level_details"

        def changed(data, fit, support=None, scale=None):
            return saved(data, fit, support)

        saved = estimator._level_details
    else:
        module = scope
        key = "_row_support"
        source = inspect.getsource(original)
        assert source.count(old) == 1
        ns = vars(scope).copy()
        exec(source.replace(old, new), ns)
        changed = ns[key]
    test = tests["test_" + name]
    with patch.object(module, key, changed):
        try:
            test(*args)
        except AssertionError:
            print(name, "failed as expected")
        else:
            raise AssertionError(name)
    test(*args)
    print(name, "passed after restoration")
