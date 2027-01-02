from collections import Counter
from pathlib import Path
import csv,gzip
p=Path("tmle/tests/canonical/few_cluster_longitudinal_designs/properties.csv")
c=Counter()
with gzip.open(Path(__file__).with_name("cells.csv.gz"),"wt") as f:
 w=csv.writer(f,lineterminator="\n")
 w.writerow(["stem","J","claim_range","bound","t_reference","iid_t_control"])
 cells={}
 for row in csv.DictReader(p.open()):
    if 'stochastic' in row["cell"]:
        k,a=row["cell"].rsplit("__",1)
        cells.setdefault(k,{})[a]=row["gated_decision"]
 for k,v in sorted(cells.items()):
    j=int(k.split("__j")[-1])
    bound="D"+(",S" if "_l3_" in k else "")+(",F" if " vs " in k else "")
    c[bound,j>=40]+=1
    w.writerow([k,j,j>=40,bound,v["t_reference"],v["iid_t_control"]])
print(c)
print("decided J range",min(int(k.split("__j")[-1]) for k in cells),max(int(k.split("__j")[-1]) for k in cells))
deferred=[r['cell'] for r in csv.DictReader(p.with_name("property-not-decided.csv").open()) if "stochastic" in r["cell"]]
print("deferred",len(deferred), "at or above 40",sum(int(k.split("__j")[-1])>=40 for k in deferred))
