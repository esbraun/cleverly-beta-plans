"""Does an untouched group of projection-methods still reproduce the run at c566a4c2 on current main? python ctm.py group draws"""
import pandas as pd,numpy as np,sys,contextlib,warnings
from tests.studies import projection_methods as S, projection_methods_properties as PR
from tests.unit._recorded_floor import recorded_limit
warnings.simplefilter("ignore")
old=pd.read_parquet(sys.argv[3] if len(sys.argv)>3 else "/tmp/chk2/first.parquet");lab=sys.argv[1];g=S.GROUP_BY_LABEL[lab]
names=[c for c in set(old.cell) if c in {x for v in S.group_cells(g).values() for x in v}]
for nm,ctx in (("main",contextlib.nullcontext),("main at the recorded limit",recorded_limit)):
    w={"estimate":[],"std_error":[]};se=[]
    with ctx():
        for r in range(int(sys.argv[2])):
            new=pd.DataFrame(PR._replicate(lab,r,"property",PR._draw(lab,r,"property"))).set_index(["property","cell"])
            o=old[(old.replicate==r)&old.cell.isin(names)].set_index(["property","cell"]);i=o.index.intersection(new.index)
            for c in w: w[c].append((abs(new.loc[i,c].astype(float)-o.loc[i,c])/abs(o.loc[i,c])).max())
            se.append((abs(new.loc[i,"estimate"].astype(float)-o.loc[i,"estimate"])/o.loc[i,"std_error"]).max())
    print(lab,nm,len(i),"cells; largest relative change",{c:f"{max(v):.1e}" for c,v in w.items()},f"estimate in SE {max(se):.1e}","draws above 1e-9:",sum(max(a,b)>1e-9 for a,b in zip(*w.values())),"of",len(se))
