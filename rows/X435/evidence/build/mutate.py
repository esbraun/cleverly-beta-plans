"""Exercise the original test functions against one in-memory fault at a time."""
import inspect
import traceback
from tests.unit import test_missingness_tilt_targeted as t
from cleverly import assessment as a
from cleverly.sensitivity import missingness as m
from cleverly.validation import _interpretation as v

def check(test, args, fn, old, new):
    print(test.__name__, fn.__name__, old, "=>", new,flush=True)
    src=inspect.getsource(fn)
    assert src.count(old)==1
    ns={}
    exec("from __future__ import annotations\n"+src.replace(old,new),fn.__globals__,ns)
    clean=fn.__code__
    try:
        fn.__code__=ns[fn.__name__].__code__
        test(*args)
    except AssertionError as e:
        frame=traceback.extract_tb(e.__traceback__)[-1]
        print("RED",frame.lineno,frame.line)
        assert frame.name==test.__name__
    else:
        raise RuntimeError("survived")
    finally:
        fn.__code__=clean
        t._study_fit.cache_clear()
    test(*args)
    print("GREEN",flush=True)

check(t.test_an_interval_tipping_value_reads_the_whole_span_it_claims,
      (t.SUPPORTED,1.5,t.WIDE,False,False),m.tipping_claim,
      "lower, upper = max(lower, -reach), min(upper, reach)","lower, upper = reach, reach")
# Reading the original search at zero models an unwarranted nonzero span.
check(t.test_a_zero_tipping_value_reads_no_tilted_limit,(),m.tipping_claim,
      "if tipping == 0.0:","if tipping == 0.0: tipping = None\n    if False:")
check(t.test_the_report_names_every_cause_of_a_descriptive_tipping_value,
      (t.EXPERIMENTAL,0.8,0.5,(t.LEVEL_WORDS,t.BETWEEN_WORDS)),a._tipping_qualification,
      "if causes.level:","if False:")
check(t.test_a_wide_outcome_model_qualifies_every_tipping_value,(),v.tilt_width,
      "def tilt_width(support: Any) -> WidthFault | None:","def tilt_width(support):\n    return None")
for test in (t.test_an_uncovered_fit_keeps_the_general_qualification,t.test_the_combined_report_reads_the_search_it_ran):
    check(test,(),a._tipping_item,'if _arguments.get("use_ci"):','if _arguments.get("use_ci") and report is not None:')
