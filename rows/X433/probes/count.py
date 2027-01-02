import csv
from collections import Counter
from tests.studies.evidence.registry import registered
from check import count

count()
hits=Counter()
for study in registered():
    path=study.artifact("summary.csv")
    if not path.exists():
        if any("paf" in e.lower() for e in study.estimands):
            print("no summary",study.slug)
        continue
    for x in csv.DictReader(path.open()):
        if "paf" in x.get("estimand","").lower() and ("cleverly" in x["implementation"] or x["implementation"] in ("drtmle","adaptive_iptw")):
            hits[study.slug]+=1
            print(study.slug,x["scenario"],x["estimand"],x.get("replicates"),x.get("coverage"))
print(hits)
from pathlib import Path
import cleverly
p=Path(cleverly.__file__).parents[2]/"tests/canonical"
for slug in ("policy_ratio_interval","x424"):
    for x in csv.DictReader((p/slug/"verdicts.csv").open()):
        if x.get("read","paf").startswith("paf"):
            print(slug,x.get("cell",x.get("law")),x.get("read","paf"),x.get("eligible",4000))
