import pandas as pd,numpy as np,sys
sys.path.insert(0,"wt");sys.path.insert(0,"wt/src")
from tests.studies import few_cluster_sequential as seq
import re
P="wt/tests/canonical/few_cluster_longitudinal_msm/"
t=pd.read_csv(P+"properties.csv",low_memory=False)
print(list(t.columns)); 
for n in(3000,5000,8000):
    print(n,seq.allowance(n),min(l for l in range(200) if seq.lost_bounds(l,n)[0]>.01))
parts=t.cell.str.extract(r"^(?P<family>ltmle_(?:in_sample|cross_fitted))_(?P<mech>known|estimated)_(?P<link>[a-z]+)-(?P<design>[^-]+)-(?P<est>.*?)__(?P<sizes>\w+?)__j(?P<j>\d+)__(?P<arm>[a-z_]+)$")
t=t.join(parts);assert parts.notna().all().all();t.j=t.j.astype(int)
r=t[t.gated_decision=="fail"].copy()
k=(r.design=="k2_l2_censored_end")&(r.link=="identity")&(r.family=="ltmle_cross_fitted")
cols=[c for c in("cell","decision_look","decision_lost","allowance","coverage","withheld","lost","shown_coverage") if c in t]
print(r[k][cols+["j"]].to_string())
print("=====")
L=pd.read_parquet(P+"property-looks.parquet")
f=L[L.decision=="fail"].copy()
f["reasons"]=[ "+".join(n for n,b in (("lost",(x.look==8000 and x.lost>x.allowance) or (x.look<8000 and x.lost_fail_bound>.01)),("cov",(x.G1_fail_bound<.9 if x.look<8000 else x.G1_pass_bound<.9)),("bias",((x.look<8000 and ((x["G2-_fail_bound"]>.25) if False else False))) ) ,) if b) for _,x in f.iterrows()]
q=f.cell.str.extract(r"^(?P<family>ltmle_(?:in_sample|cross_fitted))_(?P<mech>known|estimated)_(?P<link>[a-z]+)-(?P<design>[^-]+)-(?P<est>.*?)__(?P<sizes>\w+?)__j(?P<j>\d+)$")
print(q.isna().sum().sum()); f=f.join(q);f.j=f.j.astype(int)
k=(f.design=="k2_l2_censored_end")&(f.link=="identity")&(f.family=="ltmle_cross_fitted")
print(f[k][["cell","look","lost","allowance","lost_fail_bound","G1_point","G1_fail_bound","reasons"]].to_string())
keys=["family","design","link"]
f["avail"]=f.reasons.str.contains("lost");f["over"]=f.lost>f.allowance
top=f.j==f.groupby(keys).j.transform("max")
for c in("over","avail"):
    a=f[top].groupby(keys)[c].all();e=f.groupby(keys)[c].all();cur=a.index.get_level_values("design").str.endswith(("_survival","_competing"))
    print(c,cur.sum(),a[cur].sum(),e[cur].sum(),"end:",list(a.index[~cur&a.to_numpy()]))
x=f[f.design.str.endswith(("_survival","_competing"))]
print("curve red cells over allowance",x.over.sum(),"demonstrated",x.avail.sum(),"of",len(x)); print(x[x.over&~x.avail].groupby("look").size())
x=x[top&x.over&~x.avail] if False else x[(x.over)&(~x.avail)]
print(x.groupby(["family","design","link","j"]).size().head(30))
