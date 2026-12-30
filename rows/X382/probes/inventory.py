"""Inventory committed evidence and locate longitudinal weighting inputs.
Print candidate declarations for source inspection. A sparse file is never a zero count.
"""
import csv
import re
import subprocess
from pathlib import Path
from time import process_time
from functools import lru_cache
from tests.studies.evidence.registry import registered

root=Path(__file__).resolve().parents[4]/"tmle"
start=process_time()
index=subprocess.check_output(["git","ls-files","-t","tests/canonical"],cwd=root,text=True)
files={line[2:]:line[0] for line in index.splitlines()}
@lru_cache(None)
def scan(name):
    if not name.startswith("tests/studies/") or not name.endswith(".py"): return False,False
    src=(root/name).read_text(encoding="utf8") if (root/name).exists() else ""
    return (bool(re.search(r"\b(LTMLE|SDR|LongitudinalData)\b",src)),
            bool(re.search(r"""replicate_variance["']?\s*[:=]\s*["']refit""",src)))

studies=registered()
print(len(studies))
lines=[]
candidates=set()
for rec in studies:
    base=rec.artifacts.relative_to(root).as_posix()+"/"
    selected=[p for p in files if p.startswith(base)]
    missing=sum(files[p]=="S" for p in selected)
    count=0
    for p in selected:
        if files[p]=="S" or Path(p).name not in ("properties.csv","summary.csv","performance-tests.csv"): continue
        with (root/p).open(encoding="utf8",newline="") as handle:
            count+=max(0,sum(1 for _ in csv.reader(handle))-1)
    modules=set(rec.modules)
    for name in (rec.runner_module,rec.properties_module):
        if name: modules.add(name.replace(".","/")+".py")
    hit=any(scan(m)[0] for m in modules)
    refit=sorted(Path(m).stem for m in modules if scan(m)[1])
    candidates.update(refit)
    lines.append((base.split("/")[-2],count,missing,int(hit),",".join(refit) or "-"))
print("rows",sum(x[1] for x in lines),"sparse",sum(x[2]>0 for x in lines),
      "mentions",sum(x[3] for x in lines),"refit declarations",sorted(candidates))
with Path(__file__).with_name("inventory.txt").open("w",newline="\n") as f:
    print("directory summary_rows sparse_files longitudinal_mention refit_modules",file=f)
    for line in lines: print(*line,file=f)
print("CPU",process_time()-start)
