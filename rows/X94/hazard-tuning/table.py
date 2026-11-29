"""Old against new on the confirmation seeds: means by law and n, the paired geometric-mean ratio."""
import sys
import numpy as np, pandas as pd
df = pd.read_json(sys.argv[1], lines=True)
rows = []
for (law, n), g in df.groupby(["law", "n"], sort=False):
    o = g[g.name == "old"].set_index("seed"); w = g[g.name == "new"].set_index("seed")
    r = dict(law=law, n=n, seeds=len(o))
    for m in ("rmse", "rmse_a1", "rmse_a1_scarce", "xnll", "cpu"):
        if m not in o or o[m].isna().all():
            continue
        lr = np.log(w[m] / o[m])
        r[f"{m}_old"] = o[m].mean(); r[f"{m}_new"] = w[m].mean()
        r[f"{m}_ratio"] = np.exp(lr.mean()); r[f"{m}_ratio_se2"] = 2 * lr.std() / np.sqrt(len(lr))
    rows.append(r)
t = pd.DataFrame(rows)
pd.set_option("display.width", 250)
print(t[["law", "n", "seeds", "rmse_old", "rmse_new", "rmse_ratio", "rmse_a1_old", "rmse_a1_new", "rmse_a1_ratio"]].round(4).to_string(index=False))
print(t[["law", "n", "xnll_old", "xnll_new", "xnll_ratio", "cpu_old", "cpu_new", "cpu_ratio"]].round(4).to_string(index=False))
if "rmse_a1_scarce_old" in t:
    print(t[["law", "n", "rmse_a1_scarce_old", "rmse_a1_scarce_new", "rmse_a1_scarce_ratio"]].dropna().round(4).to_string(index=False))
for m in ("rmse", "rmse_a1", "xnll", "cpu"):
    lr = np.log(t[f"{m}_ratio"])
    print(m, "overall geometric-mean ratio", round(float(np.exp(lr.mean())), 3), "per-law:",
          {k: round(float(np.exp(np.log(v[f'{m}_ratio']).mean())), 3) for k, v in t.groupby("law")})
