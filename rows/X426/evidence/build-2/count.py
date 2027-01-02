"""Candidate reads in registered summaries. Includes related controls, not unique fits."""
import csv,re
from tests.studies.evidence.registry import registered
patterns={
"tmle_mar":".","tmle_mar_arm_indexed_cvtmle":"^l[13]_",
"tmle_mar_attributable":"^attributable_","tmle_cde":".",
"composite_tmle_targets":".","drtmle_mar":".","drtmle_mar_multi_arm":".",
"drtmle_composite":".","drtmle_oat_per_arm_strata_missing":"missing|^n_|empirical_sd|reported_se",
"ctmle_derivative":"missing_outcome","drtmle_one_wrong":"^mar_",
"in_sample_design_width":"^missing_","default_bands":"^missing_outcome",
"small_sample_wald":"mar_multi_arm|^composite"}
reg=registered()
total=0
for study in reg:
    d=study.artifacts
    if d.name not in patterns: continue
    cells=[]
    for tab in ("summary","properties"):
        with (d/(tab+".csv")).open() as f:
            for r in csv.DictReader(f):
                if tab=="summary":
                    s=r["scenario"]
                    if not (r["implementation"].startswith("cleverly") and
                            re.search(r"(^|_)mar(_|$)|missing_outcome|three_arm_missing",s) and
                            "continuous" not in s and re.match(r"(guarded_|tmle_)?(ey[01]|ey\[|ate|rr|or)",r["estimand"])): continue
                elif not re.search(patterns[d.name],r["cell"]): continue
                cells.append(int(float(r["replicates"])))
    print(d.name,len(cells),sum(cells),study.publication_policy)
    total+=sum(cells)
print(len(reg),total)
