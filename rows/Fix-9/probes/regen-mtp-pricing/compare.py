"""Compare mtp-pricing failing rows: origin/main artifacts vs fix9/regen-mtp-pricing (4956146b)."""
import pandas as pd
pd.set_option("display.width", 250)
cols = {
 "properties": ["property","cell","coverage","coverage_ci_lower","coverage_ci_upper","se_ratio","se_ratio_ci_lower","se_ratio_ci_upper","bias","bias_margin","passed","property_passed"],
 "performance-tests": ["implementation","scenario","estimand","coverage","coverage_ci_lower","coverage_floor","coverage_valid","over_covered","se_ratio","se_ratio_ci_lower","se_ratio_ci_upper","se_calibrated","bias","bias_margin","bias_equivalent","passed"],
}
keys = {"properties":["property","cell"], "performance-tests":["implementation","scenario","estimand"]}
for f, c in cols.items():
    m = pd.read_csv(f"main/{f}.csv"); r = pd.read_csv(f"regen/{f}.csv")
    j = m[c].merge(r[c], on=keys[f], suffixes=("_main","_regen"))
    bad = j[(~j.passed_main.astype(bool)) | (~j.passed_regen.astype(bool))]
    print("=====", f)
    for _, row in bad.iterrows():
        print("--", " | ".join(str(row[k]) for k in keys[f]))
        for k in c:
            if k in keys[f]: continue
            print(f"   {k:22s} main={row[k+'_main']!s:24s} regen={row[k+'_regen']!s}")
    # gate flips anywhere
    flips = j[j.passed_main.astype(bool) != j.passed_regen.astype(bool)]
    print("flips:", flips[keys[f]+["passed_main","passed_regen"]].to_string())
m = pd.read_csv("main/equivalence.csv"); r = pd.read_csv("regen/equivalence.csv")
k=["scenario","estimand","subject","reference"]
j = m.merge(r, on=k, suffixes=("_main","_regen"))
print("===== equivalence: rows", len(j), "passed main", j.passed_main.sum(), "regen", j.passed_regen.sum())
print(j[j.scenario.str.contains("tau5")][k[:2]+["mean_difference_main","mean_difference_regen","comparison_conclusion_main","comparison_conclusion_regen","reference_valid_main","reference_valid_regen"]].to_string())
