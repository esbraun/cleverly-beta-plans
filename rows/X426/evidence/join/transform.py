"""Run with base or tmle as first argument from workspace root. No disk edits."""

import inspect
import sys
import tempfile
import textwrap
import warnings
from pathlib import Path
from unittest.mock import patch

import cleverly

tree = sys.argv[1]
assert Path(cleverly.__file__).resolve() == Path(tree, "src/cleverly/__init__.py").resolve()
from cleverly.inference import influence as inf, results as res
from cleverly.estimators import TMLE
from tests.unit import test_constant_level as tests

warnings.simplefilter("ignore")
if tree == "base":
    # Execute just the added definitions against the unedited BASE module.
    source = Path("tmle/tests/unit/test_constant_level.py").read_text(encoding="utf-8")
    exec(source[source.index("def _transform_fit(") :], vars(tests))


def edit(owner, name, old, new):
    fn = getattr(owner, name)
    body = textwrap.dedent(inspect.getsource(fn))
    assert body.count(old) == 1
    scope = fn.__globals__.copy()
    exec("from __future__ import annotations\n" + body.replace(old, new), scope)
    return patch.object(owner, name, scope[name])


def change(kind):
    if kind == "median":
        return edit(inf, "restamp_parameter_statuses", "if part._restored and not part._adaptive_checked:", "if False:")
    if kind == "embedded":
        return edit(TMLE, "_stratum_estimates", "estimate._derived_inference", "estimate.inference")
    if kind == "user":
        return edit(
            res,
            "inference_status",
            "estimates[name]._derived_inference",
            "estimates[name]._level_loss or estimates[name].inference",
        )
    if kind == "addition":
        return edit(res, "transform_estimate", "estimate._contrast.mapped(slope)", "None")
    value = (
        "estimate.inference"
        if kind == "permission"
        else "estimate._level_loss or estimate.inference"
    )
    return edit(res, "transform_estimate", "estimate._derived_inference", value)


def check(kind, name, *args):
    fn = getattr(tests, "test_level_pair_" + name)
    if tree == "tmle":
        fn(*args)
    elif kind in ("addition", "unconditional"):
        return
    try:
        if tree == "base":
            fn(*args)
        else:
            with change(kind):
                fn(*args)
    except AssertionError as err:
        frame = err.__traceback__
        while frame.tb_next:
            frame = frame.tb_next
        assert frame.tb_frame.f_code is fn.__code__
        print(
            tree,
            name,
            *[x for x in args if not isinstance(x, Path)],
            kind,
            "assertion failed as expected",
        )
    else:
        raise AssertionError((name, kind, "survived"))


for route in ("rule", "coin", "long"):
    check("permission", "transform", route, True)
    check("addition", "transform", route, False)
check("unconditional", "transform_separate")
check("user", "contrast_separate")
with tempfile.TemporaryDirectory(dir="tmp") as folder:
    check("permission", "transform_saved", Path(folder))
for suffix in ("retarget", "draws", "band"):
    check("permission", "transform_" + suffix)
def test_restamp():
    f = tests._transform_fit("coin")
    d = f.contrast(tests._subtract, tests._positive_pair(f), gradient=tests._slopes)
    assert d._restored
    assert inf.restamp_parameter_statuses([{"d":d}]*3)[0]["d"].inference == "constant_arm_cell_plugin"
tests.test_level_pair_restamp = test_restamp
check("median", "restamp")
check("embedded", "embedded")
check("median", "split_mean")
