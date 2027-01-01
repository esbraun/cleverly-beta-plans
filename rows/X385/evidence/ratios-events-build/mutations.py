"""Apply isolated changes in memory. Each must break the specified assertion."""

import inspect
import warnings
from unittest.mock import patch
import pytest
from tests.unit import test_constant_level as t
from cleverly.longitudinal import estimator as m

warnings.filterwarnings("ignore")


def reject(name, test, *args):
    try:
        test(*args)
    except AssertionError:
        print(name, "caught")
    else:
        raise RuntimeError(name)


for old, new in [
    ("cell.time == h", "True"),
    ("cell.order is not None", "True"),
    ("cell.mass is not None", "True"),
    ("cell.value == 0", "True"),
    ("paid |= cell.rows", "paid[:] = True"),
    ("(own > 0)", "True"),
    ("boundary_coefficient(fit, h) != 0", "abs(boundary_coefficient(fit, h)) > 1e-12"),
    ("value == 0 and np.all", "np.all"),
]:
    source = inspect.getsource(m._covered_levels)
    assert old in source
    scope = vars(m).copy()
    exec("from __future__ import annotations\n" + source.replace(old, new), scope)
    with patch.object(m, "_covered_levels", scope["_covered_levels"]):
        if old.startswith("value"):
            reject(old, t.test_hazard_partial_payment, "ones")
        else:
            reject(old, t.test_hazard_coverage_by_row)
with patch.object(m, "_covered_levels", lambda *args: True):
    reject("positive total", t.test_hazard_partial_payment, "outside")
with (
    patch.object(m, "analytic_decision_variance", lambda variance, node: variance),
    pytest.MonkeyPatch.context() as mp,
):
    reject("full unseen width", t.test_hazard_unseen_uses_binomial, mp)
