import json, math
from scipy import stats
d=json.load(open("<scratch>/wt-read/rows/X151/fixes/F5/v0212/select.json"))
c=d["steps_1_2"]["candidates"]
Z=2.5758
for k,cand in c.items():
    if "|every|" in k: continue
    row=[]
    for band,items in cand["keyed"].items():
        pp=[];pr=[]
        for x in items:
            if x["ratio"] is None or x["hi99"] is None: pp.append(float('nan')); pr.append(x["p"]); continue
            se=(x["hi99"]-x["ratio"])/Z
            nreg=x["R"]*x["n"]/600
            sf=se*math.sqrt(x["n"]/nreg)
            pp.append(stats.norm.cdf((1.20-x["ratio"])/sf - Z)); pr.append(x["p"])
        okp=all(p==p and p>=0.9 for p in pp); okr=all(p==p and p>=0.9 for p in pr)
        nfp=sum(1 for p in pp if not(p==p and p>=0.9)); nfr=sum(1 for p in pr if not(p==p and p>=0.9))
        row.append(f"{band}: pred {okr}({nfr}/{len(pr)}) plug {okp}({nfp})")
    print(k, " | ".join(sorted(row)))
