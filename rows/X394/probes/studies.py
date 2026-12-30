"""Run on the pinned checkout. Count declarations, never interpret missing draws as zero."""
import csv, json, re
from collections import Counter
from time import process_time
start=process_time()
from tests.studies.evidence.registry import registered
from cleverly.estimators.mediation import incremental_block_names

counts=Counter()
missing=[]
flags=[]
seen=set()
for record in registered():
    slug=record.slug
    counts["registered"]+=1
    manifest=record.artifact("manifest.json")
    if not manifest.exists():
        missing.append(slug)
        continue
    obj=json.loads(manifest.read_text(encoding="utf8"))
    assert obj["slug"]==slug
    groups=list(record.scenarios.values())
    for key in obj.values():
        if isinstance(key,dict) and isinstance(key.get("scenarios"),dict):
            groups.extend(v for v in key["scenarios"].values() if isinstance(v,list) and all(isinstance(x,str) for x in v))
    names=set(record.estimands)
    for filename in ("summary.csv","properties.csv"):
        path=record.artifact(filename)
        if not path.exists():
            continue
        with path.open(encoding="utf-8-sig",newline="") as f:
            for row in csv.DictReader(f):
                counts[filename]+=1
                names.add(row.get("estimand") or row.get("cell") or "")
    counts["scenarios"]+=len(record.scenarios)
    counts["cells"]+=record.cells
    if any(len(ns)!=len(set(ns)) for ns in groups):
        flags.append((slug,"duplicate declaration"))
    for x in names:
        if not x: continue
        if x.startswith(("blip[","blip_projection[")):
            counts["blip aliases"]+=1
            if x.count(":")>2: flags.append((slug,x))
        if "][" in x and x.split("][")[0]+"]" not in names:
            if not re.fullmatch(r"[^\[\]]+\[[^\[\]]+\]\[[^\[\]]+\]",x): flags.append((slug,x))
        if re.search(r"(rmst|rmtl)_regimen\[",x):
            seen.add(slug)
        if x.count(" vs ")>1 or x.count(" @ t=")>1 or "|natural mediator" in x or x.count("][")>1 or x.count(", fold average")>1:
            flags.append((slug,x))
        if re.match(r"(ey|risk|cif)_\w+\[.* vs ",x) or re.match(r"(cif|ate|rr|rmtl)_regimen\[.*, .*, .* @ t=",x):
            flags.append((slug,x))
        if "][" in x and x.split("][")[0]+"]" not in names:
            seen.add("strata "+slug)
    if slug=="mediation-incremental":
        from tests.studies import _mediation_incremental_law as med
        labels=[i.name for i in med.interventions()]
        print("mediation",sorted(labels))
        ns=incremental_block_names(sorted(labels))
        assert labels and len(set(ns))==len(ns)
from tests.studies import continuous_survival_law as exact, continuous_time_longitudinal as panel
from cleverly.survival.result import level_name, restricted_name, contrast_name

def grid(arms,ref,causes,restricted):
    keys=[]
    for a in arms:
        for c in causes:
            keys.append(level_name(a,c,1.0))
            if a!=ref:
                keys.extend(contrast_name(h,a,ref,c,1.0) for h in ("ate_regimen","rr_regimen"))
        if restricted:
            for label in ([a] if a==ref else [a,f"{a} vs {ref}"]):
                keys.append(restricted_name("rmst_regimen",label,None,1.0))
                keys.extend(restricted_name("rmtl_regimen",label,c,1.0) for c in causes)
    counts["grids"]+=1
    if len(set(keys))<len(keys):
        flags.append(("grid",arms))
grid(exact.ARMS,exact.REFERENCE,exact.CAUSES.values(),True)
for _,arms in panel.CELLS.values():
    grid(arms,panel.laws.REFERENCE,panel.laws.CAUSES.values(),False)
import ast
from pathlib import Path
root=Path(med.__file__).parent
for path in root.rglob("*.py"):
    source=path.read_text(encoding="utf-8-sig")
    if not any(k in source for k in (" vs ","][","natural","fold"," @ t=",", stratum caps")):
        continue
    for node in ast.walk(ast.parse(source)):
        if not isinstance(node,ast.Call): continue
        for arg in node.keywords:
            if arg.arg not in ("name","regimens","arms","causes"): continue
            vals=arg.value.keys if isinstance(arg.value,ast.Dict) else [arg.value]
            if arg.arg=="causes" and isinstance(arg.value,ast.Dict): vals=arg.value.values
            for v in vals:
                if isinstance(v,ast.Constant) and isinstance(v.value,str):
                    counts["literals"]+=1
                    if any(x in v.value for x in (" vs ","][","|natural mediator","[fold ",", fold average"," @ t=",", stratum caps")) or v.value=="natural":
                        flags.append((path.name,v.lineno,v.value))
print(counts,"restricted",sorted(seen),"missing manifests",missing)
print("candidates",len(flags),flags[:20],"CPU",process_time()-start)
