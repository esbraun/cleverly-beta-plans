import csv
from pathlib import Path
from tests.studies.evidence.registry import registered
rows=list(csv.DictReader((Path(__file__).resolve().parents[3]/"X385/replay_gates.csv").open()))
studies=registered()
hits=[]
for s in studies:
    path=s.artifacts/"summary.csv"
    if path.exists() and any(r.get("implementation")==s.implementation and r.get("estimand","").startswith(("ey_regime[","ey_regimen[")) for r in csv.DictReader(path.open())):
        hits.append(s.slug)
print(len(studies),len(hits))
positive=[a for a in rows if a["flagged"].isdigit() and int(a["flagged"])]
print(len(positive),sorted(set(a["study"] for a in positive)))
focus={"deterministic-regimes","canonical-ltmle","weighted-ltmle","canonical-categorical-ltmle"}
focus|={s+"-crossfit" for s in focus if s!="deterministic-regimes"}
rows=[a for a in rows if a["study"] in focus]
print(len(rows),sum(a["flagged"]=="0" for a in rows),len(set(a["study"] for a in rows)))
