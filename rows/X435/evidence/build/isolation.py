"""Check the two call sites without drawing any sample."""
import ast
from pathlib import Path
p=Path("tests/unit/test_missingness_tilt_targeted.py")
tree=ast.parse(p.read_text())
users=set()
sites=[]
for f in ast.walk(tree):
    if not isinstance(f, ast.FunctionDef): continue
    for c in ast.walk(f):
        if not isinstance(c,ast.Call): continue
        name=ast.unparse(c.func)
        if name=="_study_fit" or name.startswith("study.draw"):
            print(f.name,c.lineno,ast.unparse(c))
            if f.name.startswith("test_"): users.add(f.name)
            if name.startswith("study.draw"): sites.append(ast.unparse(c))
assert len(users)==6
assert sites==["study.draw_from_seed(study.IN_SAMPLE, 1000, TILT_TEST_SEED)"]*2
print("six users and two isolated calls")
