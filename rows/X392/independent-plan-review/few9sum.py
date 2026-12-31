
import pandas as pd,numpy as np,glob
df=pd.concat(map(pd.read_pickle,glob.glob("few9_*_*.pkl")));df["d1"]=df.c1-df.c0;df["d2"]=df.c2-df.c0
p=pd.read_csv("../cleverly-tmle/tests/canonical/few_cluster_point_estimands/properties.csv")
p=p[p.cell.str.contains("projection_log_ratio")&p.cell.str.contains("_known-")&p.cell.str.endswith("__t_reference")]
m=p.cell.str.extract(r"^tmle_(.*?)_known-.*\\[(.*?)\\]__(.*)__j(\\d+)__".replace("\\\\","\\"));p=p.assign(fit=m[0],coef=m[1],law=m[2],J=m[3].astype(int)).set_index(["fit","coef","law","J"])
f=lambda k:df.groupby(k).agg(n=("d1","size"),old=("c0","mean"),plan=("c1","mean"),mild=("c2","mean"),d1=("d1","mean"),se1=("d1",lambda v:v.std()/len(v)**.5),d2=("d2","mean"),se2=("d2",lambda v:v.std()/len(v)**.5),lost=("w1","sum"),was=("w0","sum"))
print(f(["coef","J","fit"]).round(4).to_string())
g=f(["fit","coef","law","J"]).loc[(slice(None),"W1"),:];g["low"]=p.all_draw_ci_lower;g["plan_low"]=g.low+g.d1;print(g.sort_values("plan_low").round(4).to_string())
