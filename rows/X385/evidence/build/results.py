"""Summarize logs from check.py and compare.py, at the checkout parent."""
from pathlib import Path
from collections import Counter, defaultdict
import re,json,subprocess,sys
here=Path(__file__).resolve().parent
def save(name,content):
    (here/name).write_text(content.rstrip()+"\n",encoding="utf8",newline="\n")
def log(name):return Path("tmp",name+".log").read_text(encoding="utf8",errors="replace")
save("locations.out",subprocess.check_output([sys.executable,str(here/"locations.py")],text=True))
lines=[]
for tag in "static1 near1 baseline1 repair1 repair2 redbit greenbit repair3 new19 second2".split():
    lines.append(tag+" "+log(tag).strip().splitlines()[-1])
for tag in ("lintfinal","fmtfinal","typesfinal"):
    lines.append(log(tag).strip().splitlines()[-1])
lines.extend(line for line in log("docfinal").splitlines() if line.startswith("impact exit") or re.match(r"^docs/.*md [0-9]+$",line))
lines.append(log("sphinx").strip().splitlines()[-1])
for tag in ["base","tmle"]:
    save(tag+"-options.out",log(tag+"-options"))
    lines.append(tag+" options "+log(tag+"-options").strip().splitlines()[-1])
    save("compare-base.out" if tag=="base" else "compare.out",log(tag+"-final"))
    save(tag+"-jk.out",log(tag+"-jk"))
    lines.append(tag+" "+log(tag+"-final").strip().splitlines()[-1])
def ids(name):return set((here/(name+".list")).read_text().splitlines())
assert ids("failed")==ids("base-failed")|ids("changed")
assert not ids("base-failed")&ids("changed")
lines.append("BASE differences by file")
for k,n in sorted(Counter(x.split("::")[0] for x in ids("changed")).items()):lines.append(f"{k} {n}")
lines.append("Also failing on BASE")
for k,n in sorted(Counter(x.split("::")[0] for x in ids("base-failed")).items()):lines.append(f"{k} {n}")
missing=sorted(set(re.findall(r"tests/canonical/[\w.-]+/[\w./-]+",log("baseline1").replace("\\","/"))))
save("absent.out","\n".join(missing))
save("results.out","\n".join(lines))
before,after=[json.loads((here/(tag+".json")).read_text()) for tag in ["base","tmle"]]
for tag,items in [("base",before),("tmle",after)]:
    other=json.loads((here/(tag+"-extra.json")).read_text())
    assert not items.keys()&other.keys()
    items.update(other)
assert before.keys()==after.keys()
routes=defaultdict(Counter)
for k,(psi,se,ci,status,label,row) in after.items():
    a,b,c,s,l,r=before[k]
    assert psi==a and (not ci or (se,ci,status,label,row)==(b,c,s,l,r)),k
    count=routes[k.split("#")[0].split("/")[0]]
    count["shown" if ci else "lost" if c else "label" if s!=status else "already"]+=1
    if se!=b:count["diagnostic"]+=1
    if (l,r)!=(label,row):count["support"]+=1
keys=["shown","lost","label","already","diagnostic","support"]
def line(name,row):return " ".join([name]+[str(row[k]) for k in keys])
table=["route "+" ".join(keys)]+[line(k,r) for k,r in sorted(routes.items())]
table.append(line("total",sum(routes.values(),Counter())))
save("routes.out","\n".join(table))
print("\n".join(table))
