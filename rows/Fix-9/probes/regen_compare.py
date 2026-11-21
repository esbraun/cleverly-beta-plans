"""Compare a study's artifacts at 58538bfa with its regenerated ones: verdicts, flips, moved rows.

Usage: python regen_compare.py <dir with main/ and regen/>
"""
import pathlib, sys
import pandas as pd
d = pathlib.Path(sys.argv[1])
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 400); pd.set_option("display.max_columns", 30)
for f in ("properties", "performance-tests", "coverage-controls", "equivalence"):
    if not (d / "main" / f"{f}.csv").exists():
        continue
    m = pd.read_csv(d / "main" / f"{f}.csv"); r = pd.read_csv(d / "regen" / f"{f}.csv")
    k = [c for c in ("property", "cell", "implementation", "scenario", "estimand", "subject", "reference") if c in m.columns]
    j = m.merge(r, on=k, suffixes=("_m", "_r"), how="outer", indicator=True)
    print("=====", f, len(m), len(r), j["_merge"].value_counts().to_dict(), "passed", int(m.passed.sum()), int(r.passed.sum()))
    flips = j[j.passed_m != j.passed_r]
    for _, x in flips.iterrows():
        print("  FLIP", " | ".join(str(x[c]) for c in k), x.passed_m, "->", x.passed_r)
    reds = j[~j.passed_r.astype(bool)]
    for _, x in reds.iterrows():
        extra = " ".join(f"{c} {x[c+'_m']:.4g}->{x[c+'_r']:.4g}" for c in ("coverage", "se_ratio", "standardized_bias") if c + "_m" in x and pd.notna(x[c + "_m"]))
        print("  RED", " | ".join(str(x[c]) for c in k), "main passed", x.passed_m, extra)
