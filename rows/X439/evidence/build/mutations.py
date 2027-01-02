"""Run from the checkout with both source roots on PYTHONPATH."""
from importlib import import_module
import numpy as np
import pytest
from tests.unit import test_gformula_policy_tilt as case
from cleverly.longitudinal.regimen import Plan
ipsi = import_module("cleverly.longitudinal.ipsi")
original = ipsi.tilt_propensities
node = import_module("cleverly.longitudinal.regimen")
read = node._node_numerator

def wrong(data,plan,mechanism):
    return {t: mechanism.treatment_observed[2-t] for t in original(data,plan,mechanism)}

def unity(plan,data,time):
    if plan.regimen.is_tilt(time):
        return np.ones(data.n)
    return read(plan,data,time)

make = case.DynamicRegimen
for name, module, attr, mutant in [
    ("unity",node,"_node_numerator",unity),
    ("swap",case,"DynamicRegimen",lambda label,rules: make(label,rules[::-1])),
    ("time",ipsi,"tilt_propensities",wrong),
]:
    for first in (True,False):
        with pytest.MonkeyPatch.context() as patch:
            patch.setattr(module,attr,mutant)
            try:
                case.test_policy_beside_tilt(patch,first)
            except AssertionError as error:
                print(name,first,"caught",str(error).strip()[:160])
            else:
                raise AssertionError(name)
for first in (True,False):
    with pytest.MonkeyPatch.context() as patch:
        case.test_policy_beside_tilt(patch,first)
        print("restored",first,"passed")
