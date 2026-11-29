"""Paired ratios against a reference config: geometric means by law and n, with 2-SE bands."""
import sys, json
import numpy as np, pandas as pd
paths = sys.argv[1].split(",")
ref = sys.argv[2] if len(sys.argv) > 2 else "old"
metrics = (sys.argv[3] if len(sys.argv) > 3 else "rmse,rmse_a1,xnll").split(",")
df = pd.concat([pd.read_json(p, lines=True) for p in paths]).drop_duplicates(["name", "law", "n", "seed"], keep="last")
base = df[df.name == ref].set_index(["law", "n", "seed"])
rows = []
for name, g in df.groupby("name"):
    g = g.set_index(["law", "n", "seed"]).join(base.add_suffix("_ref"), how="inner")
    for m in metrics:
        if m not in g or g[m].isna().all():
            continue
        lr = np.log(g[m] / g[m + "_ref"]).dropna()
        cell = lr.groupby(level=["law", "n"]).mean()
        r = dict(name=name, metric=m, overall=np.exp(cell.mean()))
        se = lr.groupby(level=["law", "n"]).std() / np.sqrt(lr.groupby(level=["law", "n"]).size())
        r["lo"] = np.exp(cell.mean() - 2 * np.sqrt((se**2).sum()) / len(cell))
        r["hi"] = np.exp(cell.mean() + 2 * np.sqrt((se**2).sum()) / len(cell))
        for (law, n), v in cell.items():
            r[f"{law[:4]}{n}"] = np.exp(v)
        rows.append(r)
    rows.append(dict(name=name, metric="cpu_ratio", overall=float(np.exp(np.log(g.cpu / g.cpu_ref).mean())),
                     **{f"{l[:4]}{n}": float(np.exp(np.log(x.cpu / x.cpu_ref).mean())) for (l, n), x in g.groupby(level=["law", "n"])}))
out = pd.DataFrame(rows)
pd.set_option("display.width", 250)
for m, g in out.groupby("metric", sort=False):
    print(f"--- {m} (ratio to {ref}; <1 is better)")
    print(g.drop(columns="metric").sort_values("overall").round(3).to_string(index=False))
