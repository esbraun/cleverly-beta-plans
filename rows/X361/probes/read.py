"""python read.py known residual estimated confirm ..."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
def report(tag):
    a=pd.read_csv(tag+".csv")
    last=a.index[a.target=="end"][-1]
    a=a.iloc[:last].query("target!='end'")
    print(tag,len(a)//3,"fits",a.cpu.sum()/3/3600,"cpu h")
    for k,v in a.groupby(["k","target"]):
        lab=v[v.label=="supported"]
        print(*k,len(v),round(v.hit.mean(),4),round(v.se.mean()/v.psi.std(),3),
            "pass",int(v.score.sum()),"finite",v.lo.count(),"supported",len(lab),int(lab.hit.sum()),
            round(lab.hit.mean(),4),round(lab.se.mean()/lab.psi.std(),3),
            "warn",v.warn.fillna("-").value_counts().to_dict())
if __name__=="__main__":
    for tag in sys.argv[1:]:
        if Path(tag+".csv").exists(): report(tag)
