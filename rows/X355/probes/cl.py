import pandas as pd, glob, sys
sys.path.insert(0,"/home/user/cleverly-tmle")
from scipy.stats import beta
pd.set_option("display.width",220); pd.set_option("display.max_colwidth",90); pd.set_option("display.max_columns",30)
x=pd.concat([pd.read_csv(f) for f in glob.glob("c_*_*.csv")])
w=x[x.B>=.5]
print("fit-level estimates",len(x),"withheld",len(w)); print(w.groupby(["route","J","design","sizes"]).agg(est=("B","size"),draws=("draw","nunique"),fits=("fit","nunique"),maxB=("B","max")).round(2).to_string()); print(w.groupby(["inf","shown","route"]).size())
print("per cell (fit,estimand): most withheld of 100", w.groupby(["design","sizes","J","fit","est"]).draw.nunique().max()); print(w[w.J>10][["design","sizes","J","draw","fit","est","B","inf"]].to_string())
P="/home/user/cleverly-tmle/tests/canonical/few_cluster_longitudinal_designs/"
f=pd.read_csv(P+"point-floors.csv"); f=f[f.design.str.startswith("k3_l3")&f.kind.str.startswith("stoch")]; print(f.pivot_table(index=["design","kind"],columns="family",values="floor").to_string())
p=pd.read_csv(P+"properties.csv",low_memory=False); p["stem"]=p.cell.str.rsplit("__",n=1).str[0]; p["arm"]=p.cell.str.rsplit("__",n=1).str[1]
w=w.assign(stem=w.fit+"-"+w.design+"-"+w.est+"__"+w.sizes+"__j"+w.J.astype(str))
c=w.groupby(["stem","J","route"]).draw.nunique().rename("lost_of_100").reset_index(); q=p[p.role=="positive"]
m=c.merge(q[["stem","requested_draws","withheld_draws","all_draw_coverage","coverage_bound","se_ratio","se_ratio_bound","gated_decision","passed","property_passed","final_look"]],on="stem",how="left")
print(m.groupby(["J","route","gated_decision","passed"],dropna=False).size()); print(m[(m.J>10)|(m.passed.astype(str)=="True")].to_string())
