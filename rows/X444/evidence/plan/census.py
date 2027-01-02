"""Run with checkout as argument. Static inventory, no study imports or draws."""
from collections import Counter
import csv, re, sys
from pathlib import Path
tests = Path(sys.argv[1]) / "tests"
canon = tests / "canonical"
print("manifests", len(list(canon.rglob("manifest.json"))))
# Include helper modules and declarations, not only public estimator call sites.
for p in sorted((tests / "studies").rglob("*.py")):
    s = p.read_text()
    if re.search(r'\bid\s*=|["\']id["\']\s*:|cluster_id|\bcluster\s*=', s) and re.search(
        r'LTMLE|\bSDR\b|IPSI|GFormula|Longitudinal|DynamicRegimen|Incremental|Stochastic|Shift\(', s):
        print("inspect",p.name)
for p in sorted(canon.rglob("properties.csv")):
    if not re.search("cluster|panel|ltmle|longitudinal|msm|ipsi|sdr|gformula",p.parent.name):
        continue
    counts=Counter()
    for r in csv.DictReader(p.open()):
        cell=r.get("cell","")
        if not re.search("stochastic|incremental|tilt|policy|shift",cell,re.I):
            continue
        if p.parent.name!="few_cluster_longitudinal_designs":
            counts["inspect"]+=1
            continue
        if r["role"]!="positive": continue
        if "stochastic" not in cell:
            counts["all shift"]+=1
            continue
        group="contrast" if " vs " in cell else "mean"
        cause="end" if "_end-" in cell else "event"
        zero="L3" if "_l3_" in cell else "L2"
        counts[group,cause,zero]+=1
        counts["licensed",r["licensed"],r["gated_decision"]]+=1
    if counts: print(p.parent.name,counts)
