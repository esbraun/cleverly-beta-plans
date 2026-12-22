import pandas as pd,sys
from scipy import stats
sys.path.insert(0,"/home/user/cleverly-tmle")
from tests.studies import few_cluster_longitudinal_pilot as p, few_cluster_longitudinal_designs as d
D="/tmp/pilot/read-l2"; R=lambda n:pd.read_csv(f"{D}/{n}")
l=R("pilot-licensing.csv"); a=l.groupby(["family","design","kind","sizes"]).agg(best=("worst_ratio","min"),lic=("licensed","any")).reset_index()
m=a[~a.lic]; print("missing size types",len(m),"of",len(a)); print(m.groupby(["family","design","sizes"]).best.agg(["size","min","max"]).round(3).to_string())
c=R("pilot-cells.csv.gz"); c["regimen"]=c.regimen.fillna(""); g=R("pilot-gates.csv.gz"); n=["fit","design","sizes","clusters","estimand"]
x=c.merge(g,on=n)
mm=x[(~x.licensed)&x.gated]; print(mm.groupby("clusters").paired_ratio.median().round(3).to_dict())
kept=x.draws-x.lost
red=(stats.beta.cdf(.895,x.hits+.5,x.draws-x.hits+.5)>=.995)|(stats.beta.sf(.0125,x.lost+.5,kept+.5)>=.995)
red&=x.gated
K=["family","design","kind"]
top=x[red].groupby(K).clusters.max().rename("top"); x=x.merge(top,on=K,how="left")
moot=x.gated&(x.clusters<x.top)
t=R("pilot-timing.csv"); t["h"]=t.cpu_seconds/t.replicates*8000/3600; t=t.drop(columns="share")
gg=x[n+["licensed","heavy"]].assign(gated=x.gated&~moot)
e=p.expected_share(c,gg); q=t.merge(e,on=["fit","design","sizes","clusters"],how="left"); q.share=q.share.fillna(0)
print("keys with a clear red",len(top),"moot share",moot.sum()/x.gated.sum(),"cost",(q.h*q.share).sum(), "configs with none", (q.share==0).mean())
