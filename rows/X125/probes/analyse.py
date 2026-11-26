import sys, numpy as np, pandas as pd
from design_calc import laws
df = pd.read_parquet(sys.argv[1])
L = laws(); n = int(sys.argv[2])
for name, g in df.groupby("law"):
    law = L[name]; psi, cov, _ = law.exact(); truth = dict(zip(law.names, psi)); sd = dict(zip(law.names, np.sqrt(np.diag(cov))))
    g = g.assign(truth=g.key.map(truth))
    g["cov"] = (g.lo <= g.truth) & (g.truth <= g.hi)
    s = g.groupby("key").agg(cover=("cov", "mean"), emp_sd=("psi", "std"), mean_se=("se", "mean"), bias=("psi", "mean"), truth=("truth", "first"))
    s["bias"] -= s["truth"]; s["se_ratio"] = s.mean_se / s.emp_sd; s["oracle_se"] = s.index.map(sd) / np.sqrt(n)
    s["se_vs_oracle"] = s.mean_se / s.oracle_se
    print("==", name, "support:", g.support.value_counts().to_dict())
    print(s.loc[law.names, ["truth", "bias", "cover", "se_ratio", "se_vs_oracle"]].round(3).T.to_string())
    null = {k for k, v in truth.items() if abs(v) < 1e-12}
    for q in (0.05, 0.10):
        rej = g.assign(r=g.padj <= q, nl=g.key.isin(null))
        per = rej.groupby("rep").apply(lambda d: pd.Series(dict(V=(d.r & d.nl).sum(), R=d.r.sum(), P=(d.r & ~d.nl).sum())), include_groups=False)
        fdp = np.where(per.R > 0, per.V / per.R.clip(lower=1), 0)
        print(f"   q={q}: FDR={fdp.mean():.3f} (exp {q*len(null)/12:.3f}) FWER={(per.V>0).mean():.3f} avg power={(per.P/max(1,12-len(null))).mean():.3f}")
    # stat correlation
    Z = g.assign(z=(g.psi - g.truth) / g.se).pivot(index="rep", columns="key", values="z")[law.names]
    Rh = np.corrcoef(Z.values.T); Ro = cov / np.outer(np.sqrt(np.diag(cov)), np.sqrt(np.diag(cov)))
    off = ~np.eye(12, dtype=bool)
    print(f"   corr: max |emp - oracle| = {np.abs(Rh - Ro)[off].max():.2f}; oracle min/max {Ro[off].min():.2f}/{Ro[off].max():.2f}; emp min/max {Rh[off].min():.2f}/{Rh[off].max():.2f}")
