import csv,re
from collections import Counter
from pathlib import Path
import cleverly

root=Path(cleverly.__file__).parents[2]/"tests/canonical"
for p in sorted(root.glob("*/summary.csv")):
    c=Counter()
    for x in csv.DictReader(p.open()):
        m=re.match(r"^(par|paf)\b",x.get("estimand","").lower())
        if m and (x["implementation"].startswith("cleverly") or x["implementation"] in ("drtmle","adaptive_iptw")):
            c[m[1]]+=1
    if c:
        print(p.parent.name,c)
for slug in ("policy_ratio_interval","x424"):
    print(slug,Counter(x.get("read","paf")[:3] for x in csv.DictReader(
        (root/slug/"verdicts.csv").open()) if x.get("read","paf").startswith(("par","paf"))))
r=next(x for x in csv.reader((root/"x424/agreement.csv").open()) if x[:2]==["6","empty"])
assert r[2:4]+r[5:7]==["1480","1333","0","147"]
print(r)
