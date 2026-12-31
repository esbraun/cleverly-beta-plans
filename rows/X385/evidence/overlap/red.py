"""Exercise the four unmodified regression cases under a fixture-only probe.
Point fold-average: retain the calculated X334 diagnostic, not a public CI.
"""
import sys
import pytest
from prototype import old,P,probe,seen,constant
from cleverly._inference_status import CONSTANT_ARM_CELL_STATUS
spread=P._plugin_std_error
def diagnostic_spread(e):
    if not e.supplies_inference and e._added:
        return spread(replace(e,components=None))
    return spread(e)
from dataclasses import replace
P._plugin_std_error=diagnostic_spread
def report(e):
    if e.inference==CONSTANT_ARM_CELL_STATUS and e.components and any(x._record is not None and x._record.fold_scale is not None for x in e.components):
        original=spread(e)
        from prototype import eligible
        q=replace(e,inference='influence_curve')
        old(e)
        if eligible(q):
            object.__setattr__(e,'_hidden',q._hidden)
            object.__setattr__(e,'_added',q._added)
            assert not e.supplies_inference and e.plugin_std_error==original
            print('diagnostic only',e.name,e._added)
        return
    probe(e)
    if e.components and e._added and e.supplies_inference:print('candidate',e.name,e._added)
P.__post_init__=report
tests=['test_fold_average_record.py::test_point_parts[levels-False]',
       'test_fold_average_record.py::test_point_parts[levels-True]',
       'test_fold_average_record.py::test_longitudinal_parts[True-1-False]',
       'test_x334_design.py::test_flag_and_parts_on_a_nonzero_fit']
raise SystemExit(pytest.main(['-s','-q','--disable-warnings','--tb=short','-p','no:cacheprovider','--basetemp='+sys.argv[1],*['tests/unit/'+t for t in tests]]))
