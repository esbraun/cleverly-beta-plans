"""Attribute the mtp-policy-variance moves: refits at a1c62db0 (the old artifact's code),
1231ef9c (main at the Fix-9 base) and 58538bfa (the Fix-9 run commit) against both artifacts."""
import pandas as pd

refits = {c: pd.read_csv(f"refit-{c}.csv") for c in ("a1c62db0", "1231ef9c", "58538bfa")}
pm = pd.read_parquet("main/property-replicates.parquet"); pr = pd.read_parquet("regen/property-replicates.parquet")
am = pd.read_parquet("main/replicates.parquet"); ar = pd.read_parquet("regen/replicates.parquet")
for d in (am, ar):
    d["cell"] = d["scenario"]; d["property"] = ""
cols = ["estimate", "std_error"]
def side(frame, kind):
    return frame[frame.kind == kind]
def cmp(a, b, k):
    j = a.merge(b, on=k, suffixes=("_a", "_b"))
    j["de"] = (j.estimate_a - j.estimate_b).abs(); j["ds"] = (j.std_error_a - j.std_error_b).abs()
    return j.groupby(k[:-1]).agg(rows=("de", "size"), max_de=("de", "max"), max_ds=("ds", "max"))
pk = ["property", "cell", "replicate"]; ak = ["cell", "estimand", "replicate"]
for name, ref in (("old artifact", (pm, am)), ("regen artifact", (pr, ar))):
    for c, f in refits.items():
        print(f"===== refit {c} vs {name}")
        print(cmp(side(f, "property"), ref[0], pk).to_string())
        print(cmp(side(f, "primary"), ref[1], ak).to_string())
for a, b in (("a1c62db0", "1231ef9c"), ("1231ef9c", "58538bfa")):
    print(f"===== refit {a} vs refit {b}")
    print(cmp(side(refits[a], "property"), side(refits[b], "property"), pk).to_string())
    print(cmp(side(refits[a], "primary"), side(refits[b], "primary"), ak).to_string())
