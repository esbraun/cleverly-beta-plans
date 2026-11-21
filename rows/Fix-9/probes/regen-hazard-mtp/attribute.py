"""hazard-mtp: refits at 7c81ba65 (the old artifact's commit), 1231ef9c (main at the Fix-9 base)
and 58538bfa (the run commit) against both artifacts, per cell."""
import pandas as pd
k = ["property", "cell", "replicate"]
pm = pd.read_parquet("main/property-replicates.parquet"); pr = pd.read_parquet("regen/property-replicates.parquet")
refits = {c: pd.read_csv(f"refit-{c}.csv") for c in ("7c81ba65", "1231ef9c", "58538bfa")}
def cmp(a, b):
    j = a.merge(b, on=k, suffixes=("_a", "_b"))
    j["de"] = (j.estimate_a - j.estimate_b).abs(); j["ds"] = (j.std_error_a - j.std_error_b).abs()
    return j.groupby(["cell"]).agg(rows=("de", "size"), max_de=("de", "max"), max_ds=("ds", "max"))
for c, f in refits.items():
    for name, art in (("old artifact", pm), ("regen artifact", pr)):
        print(f"===== refit {c} vs {name}"); print(cmp(f, art).to_string())
for a, b in (("7c81ba65", "1231ef9c"), ("1231ef9c", "58538bfa")):
    print(f"===== refit {a} vs refit {b}"); print(cmp(refits[a], refits[b]).to_string())
