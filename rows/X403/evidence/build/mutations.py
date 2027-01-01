"""Run isolated controls, restoring the public API and covariance reader each time."""
from unittest.mock import patch
from dataclasses import replace
import numpy as np
import pytest
from cleverly.inference import results
from cleverly.estimators import _nuisance
from tests.unit import test_few_folds as t, test_longitudinal_repeats as joint

def check(name,call):
    try:
        call()
    except (AssertionError, AttributeError, pytest.fail.Exception) as error:
        print(name, type(error).__name__)
    else:
        raise AssertionError(name)

with patch.object(_nuisance,"split_points",lambda x: dict(x)):
    check("injected estimate",lambda:t.test_split_points(t.TMLE,2))
with patch.object(_nuisance,"split_points",lambda x:{k:replace(p,spread_scale=p.scale) for k,p in results.split_points(x).items()}):
    check("natural ratio spread",t.test_split_ratio_units)
original=results.estimate_covariance
def swapped(draw,names,**kw):
    if not hasattr(swapped,"first"):
        swapped.first=draw
    else:
        assert any(draw[n].psi!=swapped.first[n].psi for n in names)
        draw=swapped.first
    return original(draw,names,**kw)
with patch.object(results,"estimate_covariance",swapped):
    check("reuse first curve with different displacement",joint.test_covariance_is_the_median_operator_norm_candidate)
from importlib import import_module
ov=import_module("cleverly.sensitivity.omitted_variable")
for name in "_bound_rows","_fold_norm_limit":
    fn=getattr(ov,name)
    def copy(result,repeat,*args,**kw):
        return fn(result,replace(repeat),*args,**kw)
    with patch.object(ov,name,copy), pytest.MonkeyPatch.context() as mp:
        check(name,lambda:t.test_split_identity(mp))
