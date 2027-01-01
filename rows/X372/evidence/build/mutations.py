import pytest
from tests.unit import test_projection_basis_longitudinal as t
from cleverly.longitudinal import hazard as h
from tests.unit._source_mutation import mutate
original=h._coding_bound
for name,test in [("removed",lambda:t.test_relative_hidden_group(False,patch)),("zero mass",t.test_positive_mass_leverage),("stale",t.test_current_coding_bound),("unit weights",t.test_current_coding_bound),("strict equality",t.test_relative_verdict)]:
    with pytest.MonkeyPatch.context() as patch:
        if name=="removed":
            patch.setattr(h,"_coding_bound",lambda *_:0.)
        elif name=="zero mass":
            mutate(patch,h,h,"_coding_bound",[(" > 0.0]"," >= 0.0]")])
        elif name=="stale":
            mutate(patch,h,h,"walk_curve",[("del initial","origin = initial"),("_coding_bound(combination, state","_coding_bound(combination, origin")])
        elif name=="unit weights":
            mutate(patch,h,h,"_whitened",[("np.asarray(inputs.weights, dtype=float)","np.ones(inputs.n)")])
        else:
            mutate(patch,h,h,"walk_curve",[("return bound <= tol","return bound < tol")])
        try:
            if test in (t.test_positive_mass_leverage,t.test_relative_verdict): test(patch)
            else: test()
        except AssertionError: print(name,"failed as required")
        else: raise AssertionError(name)
    assert h._coding_bound is original
