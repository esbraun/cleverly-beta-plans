"""Capture every X426 bound in the original tests and the option checks."""
from pathlib import Path
import sys, runpy, warnings
import numpy as np
import pytest
from cleverly.inference import _hidden as h
from unittest.mock import patch
import routes
warnings.simplefilter("ignore")
tag=sys.argv[1]
def capture(fn):
    def wrapped(*args,**kwargs):
        value=fn(*args,**kwargs)
        samples.append(float(value))
        return value
    return wrapped
samples=[]
with patch.object(h,"_mar_bound",capture(h._mar_bound)):
    for name in ["tests","routes","combined","cde"]:
        samples.clear()
        if name=="tests":
            path="test_prejoin.py" if tag!="after" else "tmle/tests/unit/test_policy_ratio_interval.py"
            assert pytest.main(["-q","--tb=short",path,"-k","test_mar_"])==0
        elif name=="routes":
            for case in "plain shuffle weight scale cluster strata multi regime missingA stack fold calibrated repeat boot bands".split():
                routes.run(case)
        else:
            runpy.run_path(str(Path(__file__).with_name(name+".py")))
        print(name,len(samples),flush=True)
        np.save(tag+"-"+name+".npy",samples)
