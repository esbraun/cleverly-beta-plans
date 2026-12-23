import pandas as pd, importlib
from cleverly.validation._interpretation import check_scope_containment
old=pd.read_csv
def fake(*a,**k):
    d=old(*a,**k)
    if "weighted" in d: d["weighted"]="True"
    return d
pd.read_csv=fake
for m in ("refuter_calibration_point","refuter_calibration_continuous_survival"):
    T=importlib.import_module(f"tests.unit.test_{m}_registry")
    for row in ([r for r in __import__("cleverly.validation._interpretation",fromlist=["x"]).VERDICT_EVIDENCE if r.study and r.study[0]==m.replace("_","-")]):
        cells=T._cells() if m.endswith("point") else T._cells(row.instrument)
        print(m,row.instrument,sorted(row.scope.weighted),"problems",check_scope_containment(row,cells))
