"""Run in the library root with the chosen source on the import path.

Record each scalar bound, tilted row and warning under the pytest node that produced it.
A new test on the repaired branch can add records. The comparison requires all old keys.
"""
import json
import sys
import warnings
from collections import defaultdict
from functools import wraps
import numpy as np
import pytest
from cleverly.inference import _hidden as h
from cleverly.sensitivity import missingness as m

data=defaultdict(lambda: defaultdict(list))
active=None

def store(name, value):
    if active is not None:
        data[active][name].append(value)

def watch(name, original):
    @wraps(original)
    def wrapped(*a, **kw):
        result=original(*a, **kw)
        store(name,result)
        return result
    return wrapped

class Capture:
    def pytest_runtest_setup(self,item):
        global active
        active=item.nodeid
    def pytest_runtest_teardown(self,item):
        global active
        active=None
    def pytest_warning_recorded(self,warning_message,when,nodeid,location):
        if when=="runtest":
            data[nodeid]["warning"].append(warning_message.category.__name__)

def number(v):
    if isinstance(v,np.generic):
        return v.item()
    raise TypeError(type(v))

h.observed_variance=watch("bound",h.observed_variance)
h._ratio_reach=watch("fraction",h._ratio_reach)
m._tilt_payload=watch("rows",m._tilt_payload)
def run():
    status=pytest.main(["-q","--tb=short","--disable-warnings",
        "tests/unit/test_tilted_attributable.py",
        "tests/unit/test_policy_ratio_interval.py",
        "tests/unit/test_missingness_tilt_targeted.py"],plugins=[Capture()])
    with open(sys.argv[1],"w") as out:
        json.dump(data,out,default=number,separators=(",",":"))
    print("witness tests",len(data))
    raise SystemExit(status)
if __name__=="__main__":
    run()
