"""List calls that could draw registered study keys before selecting tests."""
import ast,sys,re
from pathlib import Path
seen=set()
def inspect(p):
    if not p.is_file() or p in seen: return
    seen.add(p)
    s=p.read_text()
    for n in ast.walk(ast.parse(s)):
        if isinstance(n,ast.ImportFrom) and n.module and n.module.startswith("tests."):
            path=Path(n.module.replace(".","/"))
            inspect(path.with_suffix(".py"))
            for item in n.names: inspect((path/item.name).with_suffix(".py"))
        if isinstance(n,ast.Call):
            name=ast.unparse(n.func)
            if re.search(r'(draw_scenario|replicate_seed|sample_seed|_study_fit|draw_replicate|\.draw)$',name) and 'studies' not in p.parts:
                print(p,n.lineno,name)
        if isinstance(n,ast.Constant) and n.value in (395701,935201,39638402,39638403,40827031,41263017):
            print(p,n.lineno,n.value)
for name in sys.argv[1:]: inspect(Path(name))
print(len(seen),"source files")
