import pandas as pd
R="/tmp/w/tmle/tests/canonical/few_cluster_longitudinal_"
o=pd.read_csv("/tmp/w/pl/rows/X385/probes/rev4/order.csv").head(14); T={s:pd.read_csv(R+s+"/property-timing.csv") for s in("designs","msm")}
c=e=0
for r in o.itertuples():
    t=T[r.study]; t=t[t.design==r.design]; full=(t.cpu_seconds*8000/t.replicates); k=full.groupby([t.sizes,t.clusters]).sum().max()/3600
    v=r.factor*(full.sum()/3600+r.pilot); c+=v; e+=r.entries
    print(r.rank,r.study,r.design,"entries",r.entries,"plan %.1f at 8000 %.1f cumulative %.1f longest key %.1f"%(r.total,v,c,k*r.factor),"entries so far",e)
