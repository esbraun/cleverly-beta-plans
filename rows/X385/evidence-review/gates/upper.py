"""Upper prices of the 14 queued combinations. Study seeds are per replicate, so a key's cost scales with its draws."""
import csv,pandas as pd
R="/tmp/w/tmle/tests/canonical/few_cluster_longitudinal_"
o=pd.read_csv("/tmp/w/pl/rows/X385/probes/rev4/order.csv")
key=["design","sizes","clusters","fit"]
def price(s,ds):
    t=pd.read_csv(R+s+"/property-timing.csv"); t=t[t.design.isin(ds)]
    p=pd.read_csv(R+s+"/pilot-timing.csv"); p=p[p.design.isin(ds)]
    a=(t.cpu_seconds*8000/t.replicates).sum()/3600
    # every pilot configuration, also those the old gates left out, at its larger recorded rate
    p=p.assign(rate=p.cpu_seconds/p.replicates)[key+["rate"]]; q=t.assign(rate2=t.cpu_seconds/t.replicates)[key+["rate2"]]
    m=p.merge(q,on=key,how="outer"); b=(m[["rate","rate2"]].max(axis=1)*8000).sum()/3600
    return t.cpu_seconds.sum()/3600,a,b,len(t),len(m)
for name,sel in (("queued 14",o[o["rank"]<=14]),("all 43",o)):
    T=[0]*4
    for s,g in sel.groupby("study"):
        f=1.01 if s=="designs" else 1.46; r,a,b,n,m=price(s,set(g.design)); pil=g.pilot.sum()
        print(name,s,"recorded %.1f  at 8000 %.1f  every configuration at 8000 %.1f  configs %d/%d  pilot %.1f factor %.2f"%(r,a,b,n,m,pil,f))
        T[0]+=g.total.sum(); T[1]+=f*(a+pil); T[2]+=f*(b+pil); T[3]+=f*pil
    print(name,"plan %.1f | recorded fits at 8000 %.1f | every configuration at 8000 %.1f | pilots with overhead %.1f"%tuple(T))
