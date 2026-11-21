"""mtp-policy-variance: 58538bfa artifacts (main's run) vs regenerated 1aef9366, per cell."""
import numpy as np
import pandas as pd

pd.set_option("display.width", 250)
pd.set_option("display.max_rows", 500)
for f, k in (("properties", ["property", "cell"]),
             ("performance-tests", ["implementation", "scenario", "estimand"]),
             ("coverage-controls", ["scenario", "estimand"])):
    m = pd.read_csv(f"main/{f}.csv"); r = pd.read_csv(f"regen/{f}.csv")
    j = m.merge(r, on=k, suffixes=("_m", "_r"), how="outer", indicator=True)
    print("=====", f, len(m), len(r), j["_merge"].value_counts().to_dict(),
          "passed", int(m.passed.sum()), int(r.passed.sum()),
          "flips", int((j.passed_m != j.passed_r).sum()))
print()
print("===== replicates.parquet: per scenario/estimand, max |d| estimate and std_error")
m = pd.read_parquet("main/replicates.parquet"); r = pd.read_parquet("regen/replicates.parquet")
k = ["implementation", "scenario", "estimand", "replicate"]
j = m.merge(r, on=k, suffixes=("_m", "_r"))
j["de"] = (j.estimate_m - j.estimate_r).abs(); j["ds"] = (j.std_error_m - j.std_error_r).abs()
g = j.groupby(["scenario", "estimand"]).agg(rows=("de", "size"), max_de=("de", "max"),
    moved=("de", lambda s: int((s > 1e-12).sum())), max_ds=("ds", "max"))
print(g.to_string())
print()
print("===== property-replicates.parquet: per property/cell")
m = pd.read_parquet("main/property-replicates.parquet"); r = pd.read_parquet("regen/property-replicates.parquet")
k = ["property", "cell", "replicate"]
j = m.merge(r, on=k, suffixes=("_m", "_r"), how="outer", indicator=True)
print("merge", j["_merge"].value_counts().to_dict())
j = j[j._merge == "both"]
j["de"] = (j.estimate_m - j.estimate_r).abs(); j["ds"] = (j.std_error_m - j.std_error_r).abs()
g = j.groupby(["property", "cell"]).agg(rows=("de", "size"), max_de=("de", "max"),
    moved=("de", lambda s: int((s > 1e-12).sum())), max_ds=("ds", "max"),
    nan_m=("estimate_m", lambda s: int(s.isna().sum())), nan_r=("estimate_r", lambda s: int(s.isna().sum())))
print(g.to_string())
