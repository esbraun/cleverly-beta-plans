import pickle,sys,numpy as np,pandas as pd
r=[x for f in sys.argv[1:] for x in pickle.load(open(f,"rb"))]
df=pd.DataFrame([x for x in r if x[3]!="err"],columns="fit law J coef c0 c1 w0 w1 se0 se1 log same".split());df["net"]=df.c1-df.c0
p=pd.read_csv("../cleverly-tmle/tests/canonical/few_cluster_point_estimands/properties.csv")
p=p[p.cell.str.contains("projection_log_ratio")&p.cell.str.contains("_known-")&p.cell.str.endswith("__t_reference")]
m=p.cell.str.extract(r"^(.*?)-.*\[(.*?)\]__(.*)__j(\d+)__");p=p.assign(fit=m[0],coef=m[1],law=m[2],J=m[3].astype(int)).set_index(["fit","coef","law","J"])
g=df.groupby(["fit","coef","law","J"]).agg(n=("net","size"),net=("net","mean"),sd=("net","std"));g["old"]=p.all_draw_coverage;g["margin"]=p.all_draw_ci_lower-.90
g["proj_margin"]=g.margin+g.net;g["z"]=g.net/(g.sd/np.sqrt(g.n))
print(g.sort_values("proj_margin").head(14).round(4).to_string())
w=df[df.coef=="W1"].groupby(["J"]).agg(n=("net","size"),net=("net","mean"),se=("net",lambda v:v.std()/len(v)**.5));print(w.round(4))
