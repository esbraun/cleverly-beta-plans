import numpy as np,pandas as pd
from tests.studies import boundary_node_laws as L,boundary_node_ltmle as S,sdr_repeated_properties as R
d=pd.read_parquet(S.STUDY.artifacts/"property-replicates.parquet",columns=["cell","firing"])
for c in S.CELLS:
 law=L.law_of(c.variant)
 for j,name in enumerate(["never","always"]):
  a=d[d.cell==f"{c.name}__{name}__supplemented"]
  print(c.name,name,[round(law.flag_probability(t,j,c.n,c.cluster_size),7) for t in range(1,5)],int(a.firing.sum()),len(a))
for spec in R.FIT_SETS:
 if spec[0]!="correction_necessity":continue
 d=pd.read_parquet(R.STUDY.artifacts/"property-replicates.parquet",filters=[("property","=",spec[0])])
 print("stored",len(d))
 stats=np.zeros((3,3),int)
 for (key,) in R._payloads((spec,)):
  f=R._draw(key)
  follow=f.A1==1
  for t in range(1,4):
   y=f[f"Y{t}"];a=f[f"A{t}"]
   if t>1:follow &= a==(f[f"Y{t-1}"]>0)
   follow &= y.notna()
   stats[t-1]+=[1,y[follow].nunique()==1,any(y[follow&(a==j)].nunique()==1 for j in [0,1])]
 print(stats)
