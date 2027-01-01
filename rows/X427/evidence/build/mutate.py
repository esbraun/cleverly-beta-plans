"""Run named replay mutations in memory. A failing assertion must kill each one."""

import inspect
import sys
import textwrap

import pytest

from cleverly.estimators import TMLE

RAW = ("retarget", "finish_split=True", "finish_split=False")
DRAW = "_retarget_draw"
CASES = {
    "ratio": (RAW, "test_weights"),
    "medians": (RAW, "variance_is_the_median_of_within or variance_uses_every_draw"),
    "raw": (
        RAW,
        "test_retarget_ or test_a_retarget_at_binding "
        "or test_a_retarget_to_the_population or test_a_retarget_rereads "
        "or test_derivative_retarget",
    ),
    "partner": (
        ("_leveraged", "nuisances[0].treatment_partner is not None", "True"),
        "derivative_retarget and stacked",
    ),
    "assignment": (
        ("_leveraged", "nuisances[0].folds.n == data.n", "True"),
        "derivative_retarget and stacked",
    ),
    "response": (
        ("_leveraged", "nuisances[0].missingness is not None", "True"),
        "derivative_retarget and missing_outcome",
    ),
    "cap": (
        (DRAW, 'step.failure == "max_iter_reached"', "False"),
        "checks_its_own_iteration_limit",
    ),
    "every": (
        (DRAW, 'step.failure == "max_iter_reached"', "True"),
        "checks_its_own_iteration_limit",
    ),
    "cached": ((DRAW, "[counted]", "[nuisance]"), "counts_the_supplied_response"),
    "conditional": (
        (DRAW, "g_bounds_conditional=g_bounds_conditional,", "g_bounds_conditional=None,"),
        "conditional_bounds_leave",
    ),
    "early": (
        (DRAW, "finish_split: bool = False", "finish_split: bool = True"),
        "completed_headline or finishes_once",
    ),
    "unwithhold": (
        (
            DRAW,
            "if finish_split:",
            "if finish_split:\n        estimates = {k: replace(e, "
            'inference="influence_curve") for k, e in estimates.items()}',
        ),
        "keeps_withheld",
    ),
}

name = sys.argv[1]
(method, old, new), selected = CASES[name]
original = getattr(TMLE, method)
source = textwrap.dedent(inspect.getsource(original))
assert old in source
pos = source.rindex(old)
namespace = {}
exec(
    "from __future__ import annotations\n" + source[:pos] + new + source[pos + len(old) :],
    original.__globals__,
    namespace,
)
setattr(TMLE, method, namespace[method])
modules = [
    "arm_leverage",
    "ctmle_derivative_support",
    "oat_per_arm_support",
    "oat_per_arm_crossfit_support",
]
if name == "ratio":
    modules = ["static_rr_interval"]
if name == "medians":
    modules = ["adaptive_iptw_repeats", "repeated_crossfit"]
sys.exit(
    pytest.main(
        [
            "-q",
            "-k",
            selected,
            "--tb=short",
            "--disable-warnings",
            *(f"tests/unit/test_{m}.py" for m in modules),
        ]
    )
)
