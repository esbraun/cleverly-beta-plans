"""Each source substitution lives for one test only."""

from inspect import getsource
from textwrap import dedent
from unittest.mock import patch

from cleverly.inference import _hidden as h, influence as i
from tests.unit import test_constant_level as c, test_level_bound as t


def mutant(obj, name, old, new, test):
    original = getattr(obj, name)
    source = dedent(getsource(original))
    assert source.count(old) == 1
    ns = dict(original.__globals__)
    exec(source.replace(old, new), ns)
    with patch.object(obj, name, ns[name]):
        try:
            test()
        except AssertionError:
            print(name, new, "caught")
        else:
            raise AssertionError("mutation survived")


mutant(
    h,
    "_replace_levels",
    "max(bound, subtotal[j])",
    "subtotal[j]",
    lambda: t.test_full_group(0.0),
)
mutant(
    h,
    "_full_levels",
    "m = net[rows]",
    "m = sum(abs(e[rows]/0.2) for k,_,e,_ in _groups(one,zero,alpha,slopes) if k==1)",
    t.test_level_pair_overlap,
)
mutant(
    h,
    "_replace_levels",
    "max(bound, subtotal[j])",
    "bound + subtotal[j]",
    t.test_contained_once,
)
mutant(
    i.ParameterEstimate,
    "_apply_bound",
    "(self._level_loss is not None and not self._fold_diagnostic)",
    "False",
    c.test_level_pair_limit,
)
mutant(
    h,
    "_full_levels",
    "scored = h != 0",
    "scored = (h != 0) | (~p.nodes[-1].active & (p.outcome == 1))",
    t.test_level_pair_event,
)
mutant(
    i.ParameterEstimate,
    "_pay_ratio",
    '{"rule", "share"}',
    '{"rule", "share"}, {"static", "share"}',
    t.test_level_pair_excluded,
)
mutant(
    h,
    "_adaptive_levels",
    "one.chances[col] / one.effective[col] - zero.chances[col] / zero.effective[col]",
    "(one.chances[col] - zero.chances[col]) / one.effective[col]",
    t.test_adaptive_equal_chances,
)
mutant(
    h,
    "adaptive_variance",
    "_replace_levels(levels, payments)",
    "0.0",
    t.test_adaptive_equal_chances,
)
