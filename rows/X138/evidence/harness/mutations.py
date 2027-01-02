"""Run independent arithmetic tests against isolated in-memory source variants."""

import runpy
import sys
import types
from pathlib import Path

import pytest
from cleverly.learners import _cost

source = Path(_cost.__file__).read_text()
tests = runpy.run_path("tests/unit/test_cost_forms.py")
for label, old, new in [
    ("mid dense", "(b, c, m, dense)", "(b, c, 0, dense+m)"),
    ("mid coded", "(b, c, m, dense)", "(b, c+m, 0, dense)"),
    ("swap", "b, c, m, d = shape", "d, c, m, b = shape"),
    ("u", "self.u * math.sqrt", "0 * math.sqrt"),
    ("h", "** self.h", "** 0"),
    ("premium", "p + shape[0]", "p"),
    ("kappa", "if self.e:", "if False:"),
    ("offset", "s1 + self.cpu_offset[k]", "s1"),
]:
    assert old in source
    mod = types.ModuleType("mutant")
    mod.__package__ = _cost.__package__
    sys.modules["mutant"] = mod
    exec(compile(source.replace(old, new), "variant", "exec"), mod.__dict__)  # noqa: S102
    test = tests[
        "test_edge_costs"
        if label in ("premium", "kappa", "offset")
        else "test_forest_rates_and_rare_dense_interaction"
    ]
    with pytest.MonkeyPatch.context() as patch:
        for name in ("MemberCost", "Forest", "LassoLinear"):
            patch.setitem(test.__globals__, name, getattr(mod, name))
        try:
            test(patch) if test.__name__ == "test_edge_costs" else test()
        except AssertionError:
            print(label, "red")
        else:
            raise RuntimeError(label)
