"""Run the clipped off-truth witness with one temporary substitution at a time."""
from inspect import getsource
from textwrap import dedent
from unittest.mock import patch
import pytest
from cleverly.estimators import _oat_stack as st
from cleverly.learners import parametric as p
from tests.unit.test_oat_crossfit_stack import test_polynomial_stack as check

def witness():
    with pytest.MonkeyPatch.context() as mp:
        check(mp, True)

witness()
C = st.FoldStackProblem
for label,owner,name,old,new in [
    ("scale",st,"_centered_derivative"," / s\n","\n"),
    ("clip",st,"_centered_derivative","derivative[:, 1, None]","1"),
    ("training",C,"_fold_masses","self.training[k]","1"),
    ("fold",C,"_arm_state","self.retry[j][k]","self.retry[j][(k+1)%self.n_folds]"),
    ("sign",C,"blocks","jac[ig, ib] = np.einsum","jac[ig, ib] = -np.einsum"),
]:
    original=getattr(owner,name)
    src=dedent(getsource(original))
    assert src.count(old)==1
    scope=vars(p if owner is st else st).copy()
    exec('from __future__ import annotations\n'+src.replace(old,new),scope)
    with patch.object(owner,name,scope[name]):
        try:
            witness()
        except AssertionError as exc:
            lines=str(exc).splitlines()
            print(label, "killed", next((x for x in lines if "Max absolute" in x),"stack gap"))
        else:
            raise AssertionError(label)
    assert getattr(owner,name) is original
witness()
print("restored and passed")
