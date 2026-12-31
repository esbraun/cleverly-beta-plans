"""Apply the review's three surviving mutations to functions in memory."""
from pathlib import Path
import ast
import inspect
import textwrap
from tests.unit import test_policy_ratio_interval as checks
from cleverly.inference import _hidden, influence
from cleverly.estimators import _mediation_targeting

source = Path(__file__).parents[2] / "evidence-review/build/mutations.py"
changes = ast.literal_eval(next(n.value for n in ast.parse(source.read_text()).body
                                if isinstance(n, ast.Assign)))
for key, function, test, args in [
    ("raw-order-natural", _hidden.observed_variance, checks.test_natural_raw_order, ()),
    ("mixture-weight", influence._PolicyInterval.mixture.__func__, checks.test_stratum_variance_weights, ()),
    ("med-record-k", _mediation_targeting.target_static, checks.test_mediation_rare, ("ratio",)),
]:
    _, before, after = changes[key]
    code = inspect.getsource(function)
    assert code.count(before) == 1
    code = textwrap.dedent(code.replace(before, after)).removeprefix("@classmethod\n")
    scope = {}
    exec("from __future__ import annotations\n" + code, function.__globals__, scope)
    original = function.__code__
    try:
        function.__code__ = scope[function.__name__].__code__
        test(*args)
    except AssertionError:
        print(key, test.__name__, "killed")
    else:
        raise AssertionError(key + " survived")
    finally:
        function.__code__ = original
