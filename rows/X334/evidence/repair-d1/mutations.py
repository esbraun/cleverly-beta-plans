"""Check whether losing each display decision is observable on the fitted result."""

import inspect
import warnings

import cleverly
from cleverly.estimators import iptw
from cleverly.inference import results
from tests.unit import test_adaptive_iptw_support as ai
from tests.unit import test_hidden_flag as flag
from tests.unit import test_hidden_variance_refits as refits

print(cleverly.__file__)
warnings.simplefilter("ignore")


def check(label, test, *args):
    try:
        test(*args)
    except AssertionError:
        print(label, "detected")
    else:
        raise AssertionError(label)


if "merged" in cleverly.__file__:
    check("1 one", refits.test_single_decision_bootstrap)
    check("1 several", refits.test_longitudinal_bootstrap_and_bound_replay, 120)
    check("2", flag.test_supplement_preserves_curve_error)
    check("3", refits.test_policy_bootstrap_reason)
    for form in ("targeted", "one_step"):
        for n in (1, 3):
            check(f"5 {form}/{n}", ai.test_shared_rows, form, n)
else:
    for name, expression in (
        ("smooth_contrast", "_input_reason(inputs)"),
        ("transform_estimate", "_input_reason([estimate])"),
    ):
        fn = getattr(results, name)
        source = inspect.getsource(fn)
        assert expression in source
        ns = {}
        exec(
            "from __future__ import annotations\n" + source.replace(expression, '""'),
            vars(results),
            ns,
        )
        fn.__code__ = ns[name].__code__
        check("4 " + name, flag.test_flag_unrepeated_contrast, name == "transform_estimate")
        exec("from __future__ import annotations\n" + source, vars(results), ns)
        fn.__code__ = ns[name].__code__
    iptw.experimental_for = lambda support, sentence: support
    check("5 mutation", ai.test_shared_rows, "targeted", 1)
    results._DROPPED_REASON = ""
    for n, count in ((1, 1), (3, 2)):
        check(f"6 {n}", refits.test_dropped_supplement, n, count)
