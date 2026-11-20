"""shift-policies: origin/main artifacts vs fix9/fix9/landing 09fe39c5 (shift-policies)."""
import pandas as pd
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
keys = {"properties": ["property", "cell"], "performance-tests": ["implementation", "scenario", "estimand"]}
show = {
 "properties": ["n","replicates","failed_replicates","bias","bias_margin","bias_equivalent","se_ratio","se_ratio_ci_lower","se_ratio_ci_upper","coverage","coverage_ci_lower","coverage_ci_upper","rejection_rate","slope","targeting_gain","passed","property_passed"],
 "performance-tests": ["inference_scale","bias","bias_margin","bias_equivalent","coverage","coverage_ci_lower","coverage_floor","coverage_valid","over_covered","se_ratio","se_ratio_ci_lower","se_ratio_ci_upper","se_calibrated","passed"],
}
for f in keys:
    m = pd.read_csv(f"main/{f}.csv"); r = pd.read_csv(f"regen/{f}.csv")
    j = m.merge(r, on=keys[f], suffixes=("_main", "_regen"), how="outer", indicator=True)
    print("=====", f, "rows main", len(m), "regen", len(r), j["_merge"].value_counts().to_dict())
    print("passed main", int(m.passed.sum()), "regen", int(r.passed.sum()))
    for _, row in j.iterrows():
        tag = "FLIP" if row.passed_main != row.passed_regen else ("RED" if not row.passed_regen else "")
        print(f"-- [{tag}]", " | ".join(str(row[k]) for k in keys[f]))
        if tag:
            for k in show[f]:
                if k + "_main" in row:
                    print(f"     {k:20s} main={row[k+'_main']!s:24s} regen={row[k+'_regen']!s}")
        else:
            d = []
            for k in ("bias", "coverage", "se_ratio"):
                if k + "_main" in row:
                    d.append(f"{k} {row[k+'_main']:.5g}->{row[k+'_regen']:.5g}")
            print("     ", "; ".join(d))
for f, k in (("summary", ["implementation", "scenario", "estimand"]), ("equivalence", ["scenario", "estimand", "subject", "reference"])):
    m = pd.read_csv(f"main/{f}.csv"); r = pd.read_csv(f"regen/{f}.csv")
    j = m.merge(r, on=k, suffixes=("_main", "_regen"))
    print("=====", f, len(m), len(r))
    cols = [c for c in m.columns if c not in k and m[c].dtype == object or c in ("passed",)]
    for _, row in j.iterrows():
        moved = [c for c in m.columns if c not in k and str(row[c + "_main"]) != str(row[c + "_regen"]) and m[c].dtype == object]
        print("--", " | ".join(str(row[x]) for x in k), "| non-numeric changes:", {c: (row[c+"_main"], row[c+"_regen"]) for c in moved})
