import warnings
from unittest.mock import patch
import numpy as np
import pytest
from tests.unit import test_cluster_attributable as t
from cleverly.inference import _hidden as h

warnings.simplefilter("ignore")
def check(name,fn,mutant,test):
    with patch.object(h,fn,mutant):
        try:
            test()
        except AssertionError:
            print(name,"failed as required")
        else:
            raise AssertionError(name)
    test()
    print(name,"restored and passed")

old=h._qualifying_cuts
def rows(*args,**kw):
    kw.pop("units",None)
    return old(*args,**kw)
def empty():
    with pytest.MonkeyPatch.context() as mp:
        t.test_empty_noise(mp)
check("drop E","_empty_squared",lambda d,s,m: np.zeros_like(d),empty)
check("count rows","_qualifying_cuts",rows,lambda:t.test_agreement(1.))
check("row squares","_cluster_credit",lambda a,u:a@a,t.test_signed_credit)
check("drop Gram","_cluster_noise",lambda *a:lambda b,o:np.zeros(len(b)),t.test_fold_noise)
check("zero gross","_cluster_bound",lambda x:0.,empty)

import inspect
original=h.observed_variance
src=inspect.getsource(original)
for label,old_line,new_line,test in (
    ("drop PAR noise","par_noise = z * np.sqrt","par_noise = 0.0 * np.sqrt",empty),
    ("absolute folds","abs(_mar_average(change))","_mar_average(abs(change))",t.test_signed_par_empty_folds),
):
    assert src.count(old_line)==1
    ns={}
    exec("from __future__ import annotations\n"+src.replace(old_line,new_line),vars(h),ns)
    check(label,"observed_variance",ns["observed_variance"],test)
    assert h.observed_variance is original
