import csv,subprocess
from pathlib import Path
from tests.studies.evidence.registry import registered
studies=registered()
gates=list(csv.DictReader((Path(__file__).resolve().parents[2]/"X385/replay_gates.csv").open()))
missing=set(subprocess.check_output(["git","ls-files","-t","tests/canonical"],text=True).splitlines())
total=absent=0
for s in studies:
    path=s.artifacts/"summary.csv"
    if not path.exists(): continue
    rows=[r for r in csv.DictReader(path.open()) if r.get("implementation")==s.implementation and
          r.get("estimand","").startswith(("ey_regime[","ey_regimen["))]
    if not rows: continue
    total+=1
    skip=sum(a.startswith("S tests/canonical/"+s.artifacts.name+"/") for a in missing)
    absent+=bool(skip)
    print(s.slug,skip,sorted({a["estimand"] for a in rows})[:6])
hits=[a for a in gates if a["flagged"].isdigit() and int(a["flagged"])]
print(len(studies),total,absent,len(hits),sorted(set(a["study"] for a in hits)))
focus={"deterministic-regimes","canonical-ltmle","weighted-ltmle","canonical-categorical-ltmle"}
focus|={s+"-crossfit" for s in focus if s!="deterministic-regimes"}
rows=[a for a in gates if a["study"] in focus]
print(len(rows),sum(a["flagged"]=="0" for a in rows),len(set(a["study"] for a in rows)))
