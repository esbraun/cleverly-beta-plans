"""Inventory committed summary/property rows. Run at workspace root."""
from pathlib import Path
import csv,json,time,re
start=time.process_time()
from tests.studies.evidence.registry import registered
from collections import Counter
root=Path("tmle")
studies=registered()
print("registered",len(studies))
cache={}
def flags(path):
    if path not in cache:
        code=(root/path).read_text(encoding="utf8")
        cache[path]=set(re.findall(r"\b(?:node_bounds|cluster_variance|replicate_variance|fit_warnings)\b",code))
    return cache[path]
def read(p):
    with p.open(encoding="utf-8-sig",newline="") as f:
        yield from csv.DictReader(f)
total=Counter()
near={"few_cluster_floor_ltmle","replicate_weight_ltmle","survival_node_bounds"}
for s in studies:
    d=s.artifacts
    m=json.loads((d/"manifest.json").read_text(encoding="utf8")) if (d/"manifest.json").exists() else {}
    paths=set(m.get("study_module_sha256",{}))
    paths.update(x.replace(".","/")+".py" for x in (s.runner_module,s.properties_module) if x)
    paths={k for k in paths if k.startswith("tests/studies/") and k.endswith(".py")}
    tags=set().union(*(flags(k) for k in paths if (root/k).is_file()))
    if any(not (root/k).is_file() for k in paths): print("absent module",s.name,[k for k in paths if not (root/k).is_file()])
    a=[]
    if d.name in near:
        s.runner()
        s.properties()
    for name in ("summary","properties"):
        p=d/(name+".csv")
        if not p.exists():
            print("missing",s.name,name)
            continue
        n=0
        for r in read(p):
            key=r.get("cell") or "|".join(r.get(k,"") for k in ("implementation","scenario","estimand"))
            n+=1
            if d.name in near:
                print("cell",s.name,name,key)
                if "jackknife" in key or "refit" in key: total[d.name]+=1
                total["near"]+=1
        total[name]+=n
        a.append(n)
    print("inventory",s.name,*a,",".join(sorted(tags)) or "-")
    if "node_bounds" in tags and tags.intersection({"cluster_variance","replicate_variance"}):
        print("candidate",s.name)
print(total)
print("CPU seconds",time.process_time()-start)
