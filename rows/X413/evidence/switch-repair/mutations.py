"""Apply one fault in memory, run its regression test and restore the original function."""
import inspect
import warnings
from cleverly import _cautions as ca
from cleverly.plotting import _forest
from importlib import import_module
tmle = import_module("cleverly.estimators.tmle")
from tests.unit import test_caution_display as test
def mutate(fn, old, new, check, arg=None):
    source=inspect.getsource(fn)
    assert old in source, old
    env=fn.__globals__.copy()
    exec("from __future__ import annotations\n"+source.replace(old,new),env)
    saved=fn.__code__
    try:
        fn.__code__=env[fn.__name__].__code__
        check(*([] if arg is None else [arg]))
    except AssertionError:
        print(check.__name__, old, "=>",new,"RED")
    else:
        raise RuntimeError(check.__name__)
    finally:
        fn.__code__=saved
    check(*([] if arg is None else [arg]))
    print(check.__name__,"restored GREEN")
warnings.simplefilter("ignore")
mutate(tmle._point_findings,"arm_name(data.arm_label(code))","arm_name(code)",test.test_named_levels,("placebo","high [dose]","low"))
mutate(_forest._merged_notes,"ca.lines(items)", "ca.lines(dict(items))",test.test_equal_forest_rows)
mutate(ca.export,'"non_events": value.non_events','"non_events": False',test.test_truncation_direction)
mutate(ca._rows,'if getattr(value, "supplies_inference", True):','if True:',test.test_sweep_caution_block,"constant_arm_cell")
mutate(ca.lines,"min(rows, key=", "max(rows, key=",test.test_groups_preserve_measurements)
