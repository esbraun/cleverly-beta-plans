import sys, pandas as pd
from tests.studies import projection_methods as s, projection_methods_properties as P
from tests.canonical.projection_methods import first_run as f
k=int(sys.argv[1]); g=s.GROUP_BY_LABEL["ctmle_points_4k"]; rows=[]
for i in range(k,2400,2):
    d,t=s.draw_from_seed(g.label,g.n,P.sample_seed(g.label,i,"property")); rows+=P._rows(g,i,t,s.fit_group(g,d,random_state=P.fold_seed(g.label,i,"property")))
old=f.read("property-replicates.parquet"); m=pd.DataFrame(rows).merge(old,on=["property","cell","replicate"],suffixes=("","_o"))
print(k,len(rows),len(m),[(abs(m[c]/m[c+"_o"]-1)).max() for c in ("estimate","std_error")],(m.covered!=m.covered_o).sum(),(m.rejected!=m.rejected_o).sum())
