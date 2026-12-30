import pandas as pd,os
R="/tmp/w/tmle/tests/canonical/"
o=pd.read_csv("/tmp/w/rep/fits.csv"); fl={"few_cluster_longitudinal_designs","few_cluster_point_estimands","few_cluster_longitudinal_msm"}
m=o[o.mixed&~o.study.isin(fl)]; print("studies",len(m),"prim",m.prim.sum(),"shared property",m.lo.sum())
for c in (300,400):
    tot=0; g=0; long=0
    for r in m.itertuples():
        f=R+r.study+"/properties.csv"; k=min(400*4,r.prim); 
        if os.path.exists(f) and os.path.getsize(f)>5:
            p=pd.read_csv(f,low_memory=False)
            if {"property","n","replicates"}<=set(p):
                q=p[p.replicates>0].groupby(["property","n"]).replicates.max(); g+=len(q); k+=q.clip(upper=c).sum()
        tot+=k
        if not r.point: long+=k
    print(c,"groups",g,"fits",int(tot),"in modules without TMLE(",int(long))
for s in fl:
    for ph in("pilot","property"):
        t=pd.read_csv(R+s+f"/{ph}-timing.csv"); 
        print(s,ph,round(t.cpu_seconds.sum()/3600,1),list(t.columns)[:7], "per draw",round(t.cpu_seconds.sum()/t[[c for c in t if c in("replicates","draws","fits")][0]].sum(),3) if any(c in t for c in("replicates","draws","fits")) else "")
