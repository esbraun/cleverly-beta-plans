"""List every source reader and contrast an undefined reach with the refusal text."""
import re
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier

import cleverly
from cleverly.longitudinal.estimator import _omission_text
from tests.unit.test_cumulative_bound_omission_reach import _one_node, ALWAYS

print(Path(cleverly.__file__).resolve().relative_to(Path.cwd()).as_posix())
pattern = re.compile(r"omission_reach|bound_hides\(|deciding_draw\(|_omission_pair\(|REACH_CUT|_omission_text\(")
for path in sorted(Path("src/cleverly").rglob("*.py")):
    for i,line in enumerate(path.read_text(encoding="utf8").splitlines(),1):
        if pattern.search(line):
            print(f"{path.as_posix()}:{i}", line.strip())
x=np.arange(40000)
w=x>=20000
frame=pd.DataFrame({"W":w.astype(float),"A":(x%200<np.where(w,199,120)).astype(int),
                    "Y":((x//200)%10<np.where(w,7,3)).astype(int)})
fit=_one_node(frame,0.05,outcome=DummyClassifier(),upper=0.95)
e=fit[ALWAYS]
print(e.inference, e.bound_ratio, e.omission_error, e.omission_reach)
print("warning values",_omission_text(e))
for layer, summary in (("estimate",e.summary()),("fit",fit.summary())):
    lines=" ".join(str(summary).split())
    i=lines.find("omission_reach")
    print(layer,lines[max(0,i-96):i+65] if i>=0 else "no reach text")
try:
    print(e.ci)
except Exception as exc:
    print(type(exc).__name__,str(exc)[:810])
assert np.isinf(e.omission_reach) and not e.supplies_inference
