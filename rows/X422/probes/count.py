"""Count committed evidence tables without importing study generators."""
import ast
import csv
from pathlib import Path

root=Path("tmle/tests")
src=root/"studies"
tree=ast.parse((src/"evidence/registry.py").read_text())
reg=next(f for f in tree.body if getattr(f,"name","")=="registered")
used={x.id for x in ast.walk(reg) if isinstance(x,ast.Name)}
names=[]
for stmt in ast.walk(reg):
    if not isinstance(stmt,ast.ImportFrom): continue
    for v in stmt.names:
        if v.asname in used and v.asname.startswith("ADAPTIVE_IPTW"):
            names.append(v.asname.lower())
for name in sorted(names):
    d=root/"canonical"/name
    def read(table):
        f=d/(table+".csv")
        if not f.exists():
            assert table=="agreement"
            return []
        with f.open() as handle: return list(csv.DictReader(handle))
    summary=[r for r in read("summary") if r["implementation"]=="adaptive_iptw"]
    prop=read("properties")
    for label,rows,key in [("summary",summary,"scenario"),("properties",prop,"cell"),
                            ("equivalence",read("equivalence"),"scenario"),
                            ("agreement",read("agreement"),"scenario")]:
        print(name,label,len(rows),sum("one_step" in r[key] for r in rows),
              sum("untargeted" in r[key] for r in rows))
