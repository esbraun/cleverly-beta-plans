from importlib import import_module
import numpy as np
from collections import defaultdict
import pyarrow.parquet as pq
for key in ("ltmle","ltmle_crossfit","ltmle_survival","ltmle_survival_crossfit","longitudinal_msm","ltmle_repeated","longitudinal_sdr"):
 m=import_module("tests.studies.canonical_"+key)
 for s in m.STUDY.scenarios:
  if key=="longitudinal_sdr" and s in (m.MTP,m.POLICY):continue
  cells=defaultdict(list)
  for i in range(m.PRIMARY_REPLICATES):
   f,_=m.draw_scenario(s,m.PRIMARY_N,i)
   x={k:f[k].to_numpy() for k in f}
   rep=key=="ltmle_repeated"
   for regime in ("always","never","rule"):
    mask=np.ones(len(f),bool)
    for t in range(1,4 if rep else 3):
     level=(regime!="never") if t==1 or regime!="rule" else x[f"Y{t-1}" if rep else "L2"]>0
     mask&=x[f"A{t}"]==level
     if "Y" in x and t<2:continue
     y=x["Y"] if "Y" in x else x[f"Y{t}"]
     mask&=np.isfinite(y)
     v=y[mask]
     cells[regime,t].append((len(v),np.sum(v),int(len(v)>0 and np.ptp(v)==0)))
     if not rep and "Y1" in x:mask&=y==0
  for k,z in cells.items():
   n,total,hits=np.array(z).T
   p=total.sum()/n.sum()
   print(key,s,k,len(z),min(n),sum(hits),np.mean(p**n+(1-p)**n))
 for path in m.STUDY.artifacts.glob("*replicates.parquet"):
  print(path.parent.name,path.name,pq.ParquetFile(path).metadata.num_rows)
