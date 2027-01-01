"""Run from the workspace with the library source and tests on PYTHONPATH."""

import inspect
import textwrap
from unittest.mock import patch
from tests.unit import test_zero_arm_probability as t
from cleverly.estimators import TMLE

method = TMLE._warn_on_zero_arm_probability
src = textwrap.dedent(inspect.getsource(method))
split = lambda: t.test_only_second_repeat_first_fold({"targeting_scheme": "fold"})
phase = t.test_phase_mask_underflow_and_empty_cells
for name, old, new, test in [
    ("first draw only", "enumerate(nuisances,", "enumerate(nuisances[:1],", split),
    ("pool folds", "not draw.folds.is_single", "False", split),
    (
        "pool strata",
        "strata = data.strata",
        "strata = None",
        t.test_small_stratum_below_general_warning,
    ),
    ("include zero weight", "weights) > 0", "weights) >= 0", split),
    ("include phase fills", "if data.two_phase is not None", "if False", phase),
    ("near zero", "k] == 0", "k] < 1e-12", phase),
    (
        "weighted product",
        "propensity.values[rows, k]",
        "data.weights[rows]*propensity.values[rows, k]",
        phase,
    ),
    (
        "no compression",
        "counts[arm] == cells",
        "False",
        t.test_all_cells_collapse_and_sweep_does_not_reissue,
    ),
    (
        "collapse partial",
        "counts[arm] == cells",
        "True",
        t.test_labelled_mixed_hits_in_column_order,
    ),
    (
        "drop guard",
        "or self._first_sampling_pass",
        "",
        t.test_only_reported_sampling_pass,
    ),
    ("read known", 'or draw.treatment_mechanism == "known"', "", t.test_skips),
    ("read direct", "or draw.riesz is not None", "", t.test_skips),
    (
        "first arm only",
        "enumerate(propensity.arms)",
        "enumerate(propensity.arms[:1])",
        lambda: t.test_either_arm_including_unused(("ey0",), False),
    ),
]:
    assert src.count(old) == 1, old
    ns = dict(method.__globals__)
    exec("from __future__ import annotations\n" + src.replace(old, new), ns)
    with patch.object(TMLE, method.__name__, ns[method.__name__]):
        try:
            test()
        except (AssertionError, ValueError) as exc:
            print(name, "detected", type(exc).__name__, str(exc)[:80])
        else:
            raise AssertionError(name)
    assert TMLE._warn_on_zero_arm_probability is method
