from probe import *
import importlib
from unittest.mock import patch
from cleverly.exceptions import DataError
from cleverly.validation.refute import refute
warnings.simplefilter("ignore")
v=importlib.import_module("cleverly.validation.refute")
x=frame(2)
x.loc[x.index[x.A==1][:1],"wt"]=1
d=CausalData.from_frame(x,**args())
z=engine(estimands=["ate"]).fit(d).single()
def subset():
    return len(refute(z,tests=["subset"],n_replicates=5,random_state=764321).tests[0].values)
assert subset()==4
with patch.object(v,"_WeightlessArmError",KeyError):
    try: subset()
    except DataError as e: print("skip removed, subset failed",str(e))
    else: raise AssertionError
with patch.object(v,"_subset_rows",side_effect=DataError("other error")):
    try: subset()
    except DataError as e: print("unrelated error propagated",str(e))
    else: raise AssertionError
with patch.object(TMLE,"_check_arm_weights",return_value=None):
    n=engine(estimands=["ate"],n_bootstrap=20).fit(d).single().bootstrap.n_failed
    assert n==0
    print("guard removed, failed bootstrap draws",n)
