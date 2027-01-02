"""Scan declarations without importing studies. Run from the library root."""
import ast
from pathlib import Path
mixed=[]
for path in sorted(Path("tests/studies").rglob("*.py")):
    text=path.read_text()
    if "ParametricGFormula" not in text and "gformula" not in text:
        continue
    tree=ast.parse(text)
    calls=[n for n in ast.walk(tree) if isinstance(n,ast.Call)]
    def named(n):
        return ast.unparse(n.func).split(".")[-1]
    tilts=[n for n in calls if named(n)=="Incremental"]
    if not tilts:
        continue
    print(path.name,"tilts",len(tilts))
    for n in sorted(tilts,key=lambda x:x.lineno):
        print(n.lineno,ast.unparse(n))
    for n in calls:
        if named(n)=="DynamicRegimen":
            print("check",n.lineno,ast.unparse(n))
            if any(t in set(ast.walk(n)) for t in tilts):
                mixed.append((path.name,n.lineno))
print("nested tilt candidates",mixed)
assert not mixed
# Check the printed helpers too. The width design broadcasts one policy per
# regimen, the refuter uses tilts for IPSI, and the G laws broadcast odds.
print("registered cells with a mixed g-formula regimen",len(mixed))
