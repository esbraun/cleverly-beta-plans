"""Per-scenario and per-cell movement of estimates between main/ and regen/ parquet artifacts."""
import pathlib, sys
import pandas as pd
d = pathlib.Path(sys.argv[1])
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 400)
for f, k in (("replicates", ["implementation", "scenario", "estimand"]), ("property-replicates", ["property", "cell"])):
    m = pd.read_parquet(d / "main" / f"{f}.parquet"); r = pd.read_parquet(d / "regen" / f"{f}.parquet")
    key = [c for c in k + ["replicate"] if c in m.columns]
    j = m.merge(r, on=key, suffixes=("_m", "_r"), how="outer", indicator=True)
    print("=====", f, j["_merge"].value_counts().to_dict())
    j = j[j._merge == "both"]
    j["de"] = (j.estimate_m - j.estimate_r).abs()
    g = j.groupby([c for c in k if c in j.columns]).agg(rows=("de", "size"), moved=("de", lambda s: int((s > 1e-12).sum())), max_de=("de", "max"))
    print(g.to_string())
