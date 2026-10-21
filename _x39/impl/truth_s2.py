import numpy as np, pandas as pd
from tests import long_horizon_design as D
root="/home/claude/x39root/x39-pilots/5d027b5d30711c10cb22/merged/"
gated=set(D.gated_rows())
for kind in ["truth","truth_boot"]:
    f=pd.read_csv(root+kind+".csv.gz") if kind=="truth" else None
    if f is None:
        import glob,os
        continue
    f=f[f.failure.fillna("")==""]
    out=[]
    for (stream,est),r in f.groupby(["stream","estimand"],sort=False):
        study,sc=str(stream).split("|")[1].split(":",1)
        if (study,sc,str(est)) not in gated: continue
        e=r.estimate-r.truth
        out.append((study,sc,est,len(r),r.covered.mean(),e.mean()/e.std(),r.n.iloc[0]))
    o=pd.DataFrame(out,columns="study sc est reps cov bias n".split())
    for s,g in o.groupby("study"):
        print(s, len(g), "reps", g.reps.unique(), "min cov", g["cov"].min().round(4), "mean", g["cov"].mean().round(4))
    print(o[o.study=="S2"].sort_values("cov").head(8).to_string())
    print(o[o.study=="S2"].sc.value_counts().to_string())
