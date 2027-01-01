import csv,re,sys
from pathlib import Path
for p in Path(sys.argv[1]).glob("*/summary.csv"):
    if not (p.parent/"manifest.json").exists():
        continue
    with p.open() as f:
        for x in csv.DictReader(f):
            if re.match(r"^(par|paf)\b",x.get("estimand","")) and "cleverly" in x.get("implementation",""):
                print(p.parent.name,x["scenario"],x["estimand"],x.get("replicates"),x.get("coverage"))
p=0
for w,g,ps,qs in [(.5,.4,[.25,.30],[.4,.8]),(.3,.6,[.5,.6],[.2,.5]),(.2,.25,[.9,.8],[.6,.2])]:
    for a,h in enumerate([1-g,g]):
        for y in [qs[a],1-qs[a]]:
            p+=(1-w+w*(1-h*ps[a]*y)**20)**100
print("union",p,800*p)
