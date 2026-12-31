"""Run with the development environment and the harness's detected kernel."""
from pathlib import Path
import sys, traceback
from collections import Counter
root=Path.cwd()
h=root/'plans/rows/X408/evidence/harness'
sys.path[0]=str(h)
sys.argv=['worker.py','dev','iterated_mean','0','build','scratch','test']
import worker as w, comparator as c
from schedule import RUNS
import numpy as np
assert w.Path(w.cleverly.__file__).resolve().is_relative_to(root/'tmle/src')
np.random.seed(88002)

def controls(rows):
    normal=rows
    def fail(label,callback,error):
        try: callback()
        except error as exc:
            line=traceback.extract_tb(exc.__traceback__)[-1]
            print(label,type(exc).__name__,line.lineno,line.line)
        else: raise AssertionError(label)
    src=(h/'break_comparator.py').read_text()
    exec(src[src.index('e = next(\n    f["off"]'):src.index('assert list(index_list')],dict(normal=rows,validate=c.validate,fail=fail))
