"""Attribute each moved dose-response row: refit on origin/main and on 58538bfa vs both artifacts."""
import pandas as pd
k = ["scenario", "estimand", "replicate"]
cols = ["estimate", "std_error", "initial_estimate"]
fm = pd.read_csv("refit-main.csv"); ff = pd.read_csv("refit-fix9.csv")
am = pd.read_parquet("main/replicates.parquet"); ar = pd.read_parquet("regen/replicates.parquet")
def cmp(a, b, label):
    j = a.merge(b, on=k, suffixes=("_a", "_b"))
    print(f"{label:42s} rows {len(j):3d} " + "  ".join(f"{c} max|d| {(j[c+'_a']-j[c+'_b']).abs().max():.3g}" for c in cols))
cmp(fm, am, "refit origin/main vs main artifact")
cmp(ff, ar, "refit 58538bfa vs regen artifact")
cmp(fm, ff, "refit origin/main vs refit 58538bfa")
j = fm.merge(ff, on=k, suffixes=("_main", "_fix9"))
for c in cols:
    j["d_" + c] = j[c + "_fix9"] - j[c + "_main"]
pd.set_option("display.width", 220)
print(j[k + ["d_estimate", "d_std_error", "d_initial_estimate"]].to_string())
