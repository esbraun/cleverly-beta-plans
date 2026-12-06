import traceback, numpy as np, pandas as pd
from _common import law, fit
from cleverly import PointTreatment, CausalStudy
df = law()
d = df.copy(); d.columns = [0, 1, 2, 3, "A", "Y"]
try:
    fit(d, design=PointTreatment(outcome="Y", treatment="A", adjustment=(0,1,2,3)))
except Exception:
    traceback.print_exc()
# string-digit names, pandas columns are ints: does "0" match 0?
try:
    print(fit(d, design=PointTreatment(outcome="Y", treatment="A", adjustment=("0","1","2","3"))).to_frame()["psi"].tolist())
except Exception as e:
    print("str digits:", type(e).__name__, e)
