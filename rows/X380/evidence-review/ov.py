import pandas as pd
d=pd.read_csv("/tmp/r/t/timing.csv"); d["h"]=d.cpu_seconds/3600; d["cf"]=d.fit.str.contains("cross")
q=["k1_l2_none_end","k1_l2_censored_end","k1_l3_censored_end","k2_l3_none_survival","k2_l2_censored_competing"]
d["g"]=["queued" if x in q else "continuous" if "_lc" in x else "other" for x in d.design]
print(d.groupby("g").h.agg(["sum","size"]).round(1)); print(d.groupby(["g","cf"]).h.sum().round(1)); print(d.groupby("design").h.sum().round(1).to_string())
k=d.groupby(["design","sizes","clusters"]).agg(h=("h","sum")); print("largest key now",k.h.max(),"keys",len(k), "keys at cap", (d.assign(c=d.h/d.replicates*8000).groupby(["design","sizes","clusters"]).c.sum()).nlargest(3).round(1).tolist())
