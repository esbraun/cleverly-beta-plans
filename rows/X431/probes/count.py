import csv
from pathlib import Path
from tests.studies.evidence.registry import registered

studies = registered()
possible = []
for s in studies:
    path = s.artifacts/"summary.csv"
    if path.exists() and any(r.get("implementation")==s.implementation and
                             r.get("estimand","").startswith("risk_regimen[")
                             for r in csv.DictReader(path.open())):
        possible.append(s.slug)
print(len(studies),len(possible),possible)
table = Path(__file__).resolve().parents[2]/"X385/evidence-review/event-draws/table.out"
for line in table.read_text().splitlines():
    words = line.split()
    if len(words)>8 and words[1]=="3" and words[2]=="draws":
        print(*words[:11])
