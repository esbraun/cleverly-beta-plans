"""Run T14 in memory against ten one-at-a-time implementation mutations."""
from pathlib import Path
import inspect, textwrap, traceback, warnings
import cleverly
import pytest
from cleverly.inference import influence as i
from cleverly.inference._hidden import PolicyRecord
from cleverly.longitudinal.estimator import _with_support_of
from tests.unit import test_hidden_flag as t
assert Path(cleverly.__file__).resolve()==Path.cwd()/"src/cleverly/__init__.py"
print(Path.cwd().name,"src/cleverly/__init__.py")
P=i.ParameterEstimate
warnings.simplefilter("ignore")
def run(test):
    with pytest.MonkeyPatch.context() as patch:
        if "monkeypatch" in inspect.signature(test).parameters:test(patch)
        else:test()
def mutate(label,fn,before,after,test):
    src=textwrap.dedent(inspect.getsource(fn)).replace("@property\n","")
    assert before in src,label
    ns={}
    exec(compile("from __future__ import annotations\n"+src.replace(before,after),"<mutation>","exec"),fn.__globals__,ns)
    run(test)
    old=fn.__code__
    try:
        fn.__code__=ns[fn.__name__].__code__
        run(test)
    except (AssertionError,ValueError) as err:
        f=traceback.extract_tb(err.__traceback__)
        print(label,"FAIL",type(err).__name__,next(x.line for x in reversed(f) if x.filename.endswith("test_hidden_flag.py")))
    else:raise AssertionError(label+" survived")
    finally:fn.__code__=old
    run(test)
    print("restored PASS",test.__name__)
mutate("T/V",P._hidden_factor.fget,"math.sqrt(1.0 + self._hidden / self.variance)","self._hidden / self.variance",t.test_flag_limit)
mutate("curve variance",P._hidden_factor.fget,"self.variance","self._default_variance()",t.test_flag_reported_variance)
mutate("one decision",P._several_decisions.fget,"record.decisions > 1","record.decisions >= 1",t.test_flag_one_decision)
mutate("no label",P.__post_init__,"self.support._with_flag(self._flag)","self.support",t.test_flag_limit)
mutate("no part",P.__post_init__,"self.support._with_flag(self._flag))",'self.support._with_flag(self._flag))\n                object.__setattr__(self, "_added", 0.0)',t.test_flag_limit)
mutate("redecide at end",i.interval_reference,"+ estimate._added","+ (estimate._hidden if _over_limit(math.sqrt(1+estimate._hidden/changes.get('variance',estimate.variance))) else 0.0)",t.test_flag_end)
mutate("count identities",PolicyRecord.decisions.fget,"not node.held","True",t.test_flag_one_decision)
mutate("retain replay reason",_with_support_of,"source.support._ordinary","replace(source.support, _before_flag=None)",t.test_flag_replay)
mutate("combine displayed records",i.median_estimates,"{part.support._ordinary for part in parts}","{part.support for part in parts}",t.test_flag_median)
mutate("copy report flag",i.carry_support,"return found","return {k: replace(v, _inherited_flag=reported[k]._flag) for k,v in found.items()}",t.test_flag_median)
