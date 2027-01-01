from pathlib import Path
import csv
import re

root = Path("tmle/tests")
for f in (root/"studies").rglob("*.py"):
    if re.search(r"\b(?:missingness_tilt|_targeted_tilt|_tilt_frame|tipping_gamma)\(", f.read_text()):
        print(f.name)
a = root/"canonical/policy_ratio_interval"
b = root/"canonical/missingness_tilt_inference"
p = [r for r in csv.DictReader((a/"verdicts.csv").open())
     if re.fullmatch("pa[rf]_-?[12]", r["read"])]
q = [r for r in csv.DictReader((b/"summary.csv").open())
     if r["estimand"].startswith(("par[", "paf["))]
print(len(p), sum(int(r["eligible"]) + round(4000*float(r["withheld"])) for r in p),
      sum(round(4000*float(r["withheld"])) for r in p))
print(len(q), sum(int(r["replicates"]) for r in q))
for f in (a/"rows.parquet", b/"replicates.parquet", b/"property-replicates.parquet"):
    print(f.name, f.exists())
