"""Inspect weight-bearing fit calls and their helpers in each dose registration."""
from inventory import *
sites=set()
for record in registered():
    modules=[Path(f) for f in record.modules if f.startswith("tests/") and f.endswith(".py") and "evidence/" not in f]
    if not any(scan(p)[0] for p in modules):continue
    for path in modules:
        if not scan(path)[1] or path in sites:continue
        sites.add(path)
        for n in ast.walk(ast.parse(path.read_text())):
            if isinstance(n,ast.Call):
                name=ast.unparse(n.func).split(".")[-1]
                for k in n.keywords:
                    if k.arg in ("weights","phase_two","two_phase","replicate_variance","weight_column") and name not in ("average","bincount","histogram","cov","choice"):
                        print(path.name,n.lineno,name,ast.unparse(k)[:94])
            if isinstance(n,ast.Dict):
                for k,v in zip(n.keys,n.values):
                    if isinstance(k,ast.Constant) and k.value in ("weights","two_phase","phase_two"):
                        print(path.name,n.lineno,"dict",k.value,ast.unparse(v)[:90])
