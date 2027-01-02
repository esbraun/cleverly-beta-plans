import csv,re
from tests.studies.evidence.registry import registered
n=0
seen=set()
for study in registered():
    path=study.artifact("summary.csv")
    aliases=[k for k in study.estimands if re.search(r"par\b|paf\b|attributable",k,re.I)]
    if aliases: print("names",study.slug,sorted(aliases))
    if not path.exists() or not study.artifact("manifest.json").exists(): continue
    with path.open() as f:
        for x in csv.DictReader(f):
            if re.match(r"^(par|paf)\b",x.get("estimand","")) and "cleverly" in x.get("implementation",""):
                n+=1
                seen.add(study.slug)
                print(study.slug,x["scenario"],x["estimand"],x.get("replicates"),x.get("coverage"))
print(n,len(seen))
p=0
for w,g,ps,qs in [(.5,.4,[.25,.30],[.4,.8]),(.3,.6,[.5,.6],[.2,.5]),(.2,.25,[.9,.8],[.6,.2])]:
    for a,h in enumerate([1-g,g]):
        for y in [qs[a],1-qs[a]]:
            p+=(1-w+w*(1-h*ps[a]*y)**20)**100
print("union",p,800*p)
