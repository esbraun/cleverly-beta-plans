"""Trace constructor dispatch on reassembly without changing method results."""

import sys
from dataclasses import replace

from cleverly.inference._hidden import hidden_variance
from cleverly.inference.influence import ParameterEstimate
from matrix import build, diff, np, tree

assert tree == "tmle"
methods = {
    getattr(ParameterEstimate, name).__code__: name
    for name in (
        "_resolve_level",
        "_resolve_contrast",
        "_assemble_difference",
        "_apply_bound",
    )
}


def trace(frame, event, arg):
    if event == "call" and frame.f_code in methods:
        calls.append(methods[frame.f_code])


def check(label, e, expected, **changes):
    calls.clear()
    sys.setprofile(trace)
    try:
        value = replace(e, **changes)
    finally:
        sys.setprofile(None)
    print(label, " ".join(calls), value.inference, value._added)
    assert calls == expected, label
    if pay not in expected:
        assert value._added == value._hidden == 0
    return value


calls = []
level, contrast, assemble, pay = methods.values()
f = build("rule", sparse=True)
names = list(f.estimates)
d = f.contrast(diff, names)
q = f.ratio(*names)
assert d._contrast and not d.skew_interval and q._contrast and q.skew_interval
check("difference", d, [assemble, pay])
check("ratio", q, [contrast, pay])
check("flat", q, [contrast, pay], variance=0)
for key, value in [
    ("inference", "constant_node_plugin"),
    ("n_clusters", 15),
    ("reference_df", 8.0),
    ("deciding_df", 9.0),
    ("curve_t_reference", True),
    ("replicate", object()),
]:
    check(key, q, [contrast], **{key: value})
for key, value in [
    ("inference", "constant_node_plugin"),
    ("components", None),
    ("bounds", None),
    ("scale", "level"),
]:
    check(key, d, [assemble], **{key: value})
a, b = d.components
for other in (
    None,
    a._record,
    replace(b._record, population=replace(b._record.population, target=(2, None))),
):
    x = check("bad pair", d, [assemble], components=(a, replace(b, _record=other)))
    assert x.support.label == "experimental"
assert hidden_variance(a._record, a._record, 0.05) == 0
assert np.isnan(hidden_variance(a._record, a._record, 0.05, require_group=True))
held = build("rule", hit=True)
r = held.contrast(diff, names)
assert r._restored
check("returned", r, [level, assemble, pay])
check(
    "both fields", r, [level, assemble, pay], _contrast=q._contrast, skew_interval=True
)
for key, value in [
    ("_level_records", ()),
    ("outcome_family", "gaussian"),
    ("components", None),
    ("scale", "ratio"),
    ("inference", "separated_score_plugin"),
    ("sampled_clusters", 15),
    ("replicate", object()),
    ("jackknife", object()),
    ("policy", object()),
]:
    x = check(
        key, r, [level], _contrast=q._contrast, skew_interval=True, **{key: value}
    )
    assert not x.supplies_inference
print("dispatch checks passed")
