"""Crosswalk the timed fit sets to committed rows. Aggregate and derived rows do not draw."""
import csv,json,subprocess
from pathlib import Path
from collections import Counter
out=Path(__file__).parent
def lines(name):
    return [json.loads(r) for r in (out/name).read_text().splitlines()]
runs=lines("smoke3.txt")
keys={k.split("/")[-1] for row in runs for k in row[0].split(",")}
files=set(subprocess.check_output(["git","-C","tmle","ls-files","tests/canonical"],text=True).splitlines())
for name,start in [("few_cluster_floor_tmle","ltmle_in_sample"),("few_cluster_floor_ltmle","ltmle_cross_fitted"),("replicate_weight_ltmle","L31"),("survival_node_bounds","")]:
    block=[r for r in runs if (r[0].startswith(start) if start else "/" in r[0])]
    print(name,len(block),[round(sum(v[i] for v in block),4) for i in range(1,5)])
    for table in ("properties","summary"):
        path=f"tests/canonical/{name}/{table}.csv"
        assert path in files
        total=Counter()
        with open("tmle/"+path,encoding="utf8",newline="") as f:
            for r in csv.DictReader(f):
                k=r.get("cell") or "|".join(r.get(a,"") for a in ("implementation","scenario","estimand"))
                status="draw" if table=="properties" and k in keys else "unfitted"
                print(table,status,k)
                total[status]+=1
        print("total",table,dict(total))
print("rates3 columns are tag, seed, converged, warnings, returns, matching indices, later fold indices, shown, CPU seconds")
for tag in ("policy","default","common","rare","hazard"):
    a=[r for r in lines("rates3.txt") if r[0]==tag]
    print(tag,len(a),"hit, converged hit, previously quiet hit, later fold, shown hit, CPU s",
          sum(bool(r[5]) for r in a),sum(r[2] and bool(r[5]) for r in a),
          sum(not r[3] and bool(r[5]) for r in a),sum(len(r[6]) for r in a),
          sum(r[7] and bool(r[5]) for r in a),round(sum(r[8] for r in a),3))
