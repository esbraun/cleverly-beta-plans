"""Attribute the shift-policies moves: refit on origin/main and on 58538bfa vs both artifacts."""
import pandas as pd
k = ["scenario", "estimand", "replicate"]
cols = ["estimate", "std_error"]
fm = pd.read_csv("refit-main.csv"); ff = pd.read_csv("refit-fix9.csv")
am = pd.read_parquet("main/replicates.parquet"); ar = pd.read_parquet("regen/replicates.parquet")
am = am[am.implementation == "cleverly"]; ar = ar[ar.implementation == "cleverly"]
def cmp(a, b, label):
    j = a.merge(b, on=k, suffixes=("_a", "_b"))
    print(f"{label:40s} rows {len(j):3d} " + "  ".join(f"{c} max|d| {(j[c+'_a']-j[c+'_b']).abs().max():.3g}" for c in cols))
cmp(fm, am, "refit origin/main vs 58538bfa artifact")
cmp(ff, ar, "refit 58538bfa vs regen artifact")
cmp(fm, ff, "refit origin/main vs refit 58538bfa")
r = pd.read_parquet("regen/replicates.parquet"); m = pd.read_parquet("main/replicates.parquet")
for impl in ("lmtp",):
    j = m[m.implementation == impl].merge(r[r.implementation == impl], on=k, suffixes=("_a", "_b"))
    print(impl, "rows", len(j), "max|d| estimate", (j.estimate_a - j.estimate_b).abs().max())
