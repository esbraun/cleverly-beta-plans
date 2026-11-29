import sys, pandas as pd, numpy as np
d = pd.concat([pd.read_json(f, lines=True) for f in sys.argv[1:]])
d = d[d.name.isin(["base","silu_lr3e-3","silu_lr3e-3_p40","silu_lr3e-3_p40_wd1e-1","silu_lr3e-3_p40_wd1e-2"])].drop_duplicates(["name","law","task","n","seed"])
pd.set_option("display.width", 300)
w = d.pivot_table(index=["law","task","n","seed"], columns="name", values="err")
for c in ["silu_lr3e-3_p40","silu_lr3e-3_p40_wd1e-1","silu_lr3e-3_p40_wd1e-2"]:
    sub = w[["base", c]].dropna()
    lr = np.log(sub[c]/sub["base"])
    s = lr.groupby(level=[0,1,2]).agg(["mean","sem","size"])
    s["ratio"] = np.exp(s["mean"]); s["lo"]=np.exp(s["mean"]-2*s["sem"]); s["hi"]=np.exp(s["mean"]+2*s["sem"])
    print(c); print(s[["ratio","lo","hi","size"]].round(3).to_string())
    print("per law geo:", np.exp(lr.groupby(level=0).mean()).round(3).to_dict(), "overall", round(float(np.exp(lr.mean())),3))
m = d.groupby(["law","task","n","name"]).err.mean().unstack()
print(m.to_string(float_format=lambda x: f"{x:.4g}"))
