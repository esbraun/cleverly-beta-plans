import sys, numpy as np, pandas as pd
from scipy.stats import norm
Z = norm.ppf(0.975)
d = pd.read_parquet(sys.argv[1]); rows = []
for (cfg, est, name), g in d.groupby(["cfg", "est", "estimand"]):
    err = (g.psi - g.truth).to_numpy(); sd = err.std(ddof=1); w = g.se_wald.to_numpy()
    r = dict(cfg=cfg, est=est, q=name[:3], R=len(g), wald_cov=(np.abs(err) <= Z * w).mean(), wald_ser=w.mean() / sd, wald_cv=w.std() / w.mean())
    for lv in ("d3", "d5"):
        pw = np.sqrt(np.maximum(g[f"v_{lv}"].to_numpy(), 0) / g.n.to_numpy()); m = np.maximum(w, pw)
        q = pd.qcut(m, 4, labels=False, duplicates="drop"); cov = np.abs(err) <= Z * m
        r.update({f"{lv}_pw_ser": pw.mean() / sd, f"{lv}_max_cov": cov.mean(), f"{lv}_max_ser": m.mean() / sd,
                  f"{lv}_max_lowQ": cov[q == 0].mean(), f"{lv}_share": (pw > w).mean(), f"{lv}_nonpos": int((g[f"v_{lv}"] <= 0).sum())})
    rows.append(r)
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
print(pd.DataFrame(rows).round(3).to_string())
