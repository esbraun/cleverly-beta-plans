"""Run from tmle. Mutate one loaded function at a time, restoring it on every path."""
import inspect, textwrap, warnings, sys
from importlib import import_module
from unittest.mock import patch
from pathlib import Path
import pytest
import cleverly
from tests.unit import test_constant_level as t
from cleverly.longitudinal import estimator as E, sequential as S
from cleverly import _model_scope as M
from cleverly.estimators import TMLE
T=import_module("cleverly.estimators.tmle")
I=import_module("cleverly.estimators.iptw")
assert Path(cleverly.__file__).resolve().is_relative_to(Path.cwd()/"src")
print("tmle/src/cleverly/__init__.py")
warnings.simplefilter("ignore")
failures=[]
def run(case,mod,name,old,new,test,*args):
    if name=='constant_levels' and test not in [t.test_hidden_outcomes,t.test_scored]:mod=E
    original=getattr(mod,name)
    src=textwrap.dedent(inspect.getsource(original))
    assert old in src,(name,old)
    d={}
    exec("from __future__ import annotations\n"+src.replace(old,new),inspect.unwrap(original).__globals__,d)
    with patch.object(mod,name,d[name]):
        try:test(*args)
        except AssertionError:
            print("FAIL as required",case,test.__name__,*(a for a in args if not isinstance(a,pytest.MonkeyPatch)),flush=True)
        except Exception as exc:
            print("ERROR",case,type(exc).__name__,str(exc)[:120],flush=True)
            failures.append(case)
        else:
            print("SURVIVED",case,flush=True)
            failures.append(case)
    assert getattr(mod,name) is original
run("T7 scored moves",T,"_arms_read_by_code","if outcome is not None and policies.component_codes is not None:","if False:",t.test_course,1,True)
R=import_module("cleverly.inference.results")
def derived():
    result=t.fit(t.panel())
    assert not result.contrast(lambda x:100*x[0],["ey_regimen[r]"]).supplies_inference
run("T5 inherit",R,"inference_status","return precedent_status(statuses)","return 'influence_curve'",derived)
run("T10 learned",T,"_arms_read_by_code","if outcome is not None and hits is not None:","if False:",t.test_learned)
