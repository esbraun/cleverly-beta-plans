"""Share of few-cluster cells under 0.90. Run in tests/canonical of a full cleverly-tmle checkout."""
import pandas as pd
A=[]
for d in ("few_cluster_point_estimands","few_cluster_longitudinal_designs","few_cluster_longitudinal_msm"):
    p=pd.read_csv(f"{d}/properties.csv",usecols=lambda c:c in("cell","role","all_draw_coverage","requested_draws","replicates","withheld_draws"))
    p=p[p.role=="positive"].copy(); p["j"]=p.cell.str.extract(r"__j(\d+)").astype(float)
    p["shown"]=(p.replicates-p.withheld_draws)/p.requested_draws
    p["cov"]=(p.all_draw_coverage/p.shown.where(p.shown>0)).clip(upper=1); p["study"]=d
    p=p[p.shown>=.98]; p["learned"]=p.cell.str.contains("learned_rule"); A.append(p)
a=pd.concat(A); a["bin"]=pd.cut(a.j,[0,4,9,19,29,60],labels=["<=4","5-9","10-19","20-29","30+"])
g=lambda x:x.groupby(["study","bin"],observed=True)["cov"].agg(n="size",median="median",p5=lambda s:s.quantile(.05),lt90=lambda s:(s<.90).mean(),lt85=lambda s:(s<.85).mean()).round(4)
print(g(a).to_string()); print("without learned rule"); print(g(a[~a.learned]).loc["few_cluster_point_estimands"].to_string())
b=a[(a.j>=20)&(a["cov"]<.90)]; print(len(b)); print(b.cell.str.replace(r"__j.*","",regex=True).str.split("__").str[-1].value_counts().head(12).to_string())
