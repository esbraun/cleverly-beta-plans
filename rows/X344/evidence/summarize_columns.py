"""Writes columns.csv: one line per run of pit_width.py, path_width.py and dose_drift.py."""
import glob, os, re, sys
import numpy as np, pandas as pd
rows = []
for f in sorted(glob.glob(sys.argv[1] + "/*.csv")):
    name = os.path.basename(f)[:-4]
    if name.startswith(("dose-", "bins-", "try", "dose-try")):
        continue
    t = pd.read_csv(f)
    for c in ("survival", "censoring", "visit"):
        if f"{c}_p" in t:
            ok = t[f"{c}_p"].notna(); r = (t[f"{c}_p"][ok] < .05).mean(); m = int(ok.sum())
            s = t[f"{c}_statistic"][ok] / t[f"{c}_df"][ok]
            rows.append(dict(run=name, law=name.split("-")[0], n=t.n[0], kind=t.kind[0], columns=int(t["columns"].max() if "columns" in t else t.d[0]),
                             reading=c, draws=m, errors=len(t) - m, rejects=round(r, 4), mc_error=round((r * (1 - r) / m) ** .5, 4), stat_per_df=round(s.mean(), 3)))
pd.DataFrame(rows).to_csv(sys.argv[2], index=False)
