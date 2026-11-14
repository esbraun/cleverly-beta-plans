import glob, numpy as np, pandas as pd
a = pd.concat([pd.read_csv(f) for f in sorted(glob.glob("out_*.csv"))])
d = a[a["error"].isna()]
print("draws", d.draw.nunique(), "error rows", len(a)-len(d))
rng=np.random.default_rng(1)
for name, g in d.groupby("estimand", sort=False):
    ic=g.se_ic.to_numpy(); pv=g.se_mb.to_numpy(); n=len(g)
    b=[]
    for _ in range(2000):
        i=rng.integers(0,n,n); b.append(pv[i].mean()/ic[i].mean())
    print(f"{name[:48]:48s} n={n} meanPV/meanIC={pv.mean()/ic.mean():.3f}  95% [{np.quantile(b,0.025):.3f}, {np.quantile(b,0.975):.3f}]")
