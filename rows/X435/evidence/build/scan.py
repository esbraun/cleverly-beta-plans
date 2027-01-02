"""Inventory unit-test call sites without importing the studies."""
from pathlib import Path
import ast,re
from tests.tiers import tier_of
out=Path(__file__).parent
indexed=set()
for source in Path("tests/studies").rglob("*.py"):
    for fn in ast.parse(source.read_text()).body:
        if isinstance(fn,ast.FunctionDef) and fn.name in {"draw","sample"} and any(a.arg in {"replicate","index","rep","i"} for a in fn.args.args):
            indexed.add((".".join(source.with_suffix("").parts),fn.name))
logs={k:[] for k in ("imports","calls","candidates","scenarios","direct")}
for p in sorted(Path("tests/unit").rglob("*.py")):
    if p.name=="test_missingness_tilt_targeted.py": continue
    src=p.read_text()
    tree=ast.parse(src)
    imports={}
    bindings={}
    parents={child:parent for parent in ast.walk(tree) for child in ast.iter_child_nodes(parent)}
    def scope(node):
        while not isinstance(node,(ast.Module,ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)):
            node=parents[node]
        return node
    hits={}
    for n in ast.walk(tree):
        if isinstance(n,(ast.ImportFrom,ast.Import)):
            for i in n.names:
                path=(getattr(n,"module",None) or "")+"."+i.name
                if "studies" in path:
                    imports[i.asname or i.name.split(".")[0]]=path
                    bindings.setdefault(scope(n),{})[i.asname or i.name.split(".")[0]]=path
                    logs["imports"].append(f"{p}:{n.lineno} {path}")
    for n in ast.walk(tree):
        if not isinstance(n,ast.Call): continue
        name=ast.unparse(n.func)
        first=name.split(".")[0]
        method=name.split(".")[-1]
        owner=scope(n)
        while first not in bindings.get(owner,{}) and owner is not tree:
            owner=scope(parents[owner])
        module=bindings.get(owner,{}).get(first,"")
        if method not in {"draw_scenario","draw","sample","_draw","draw_from_seed","draw_replicate","replicate_seed","sample_seed","stream_seed","draw_and_fit","generate_property_rows","_draw_sample"} and not (first in imports and re.search("draw|sample",module.split(".")[-1])): continue
        call=ast.unparse(n)
        logs["calls"].append(f"{p}:{n.lineno} {tier_of(p)} {module} {call[:230]}")
        if method in {"draw","sample","draw_from_seed","_draw","draw_replicate"} and ((module,method) in indexed or re.search(r"replicate_seed\(|\.STREAMS?\b|PRIMARY_STREAM|PROPERTY_STREAM|properties\..*seed\(|STUDY.seed|sample_rng\(|draw_seed\(",call)): hits.setdefault("direct",[]).append(n.lineno)
        if method=="draw_scenario": hits.setdefault("scenarios",[]).append(n.lineno)
        elif imports and (method in {"_draw","draw_and_fit","generate_property_rows","draw_replicate","_draw_sample"} or (method in {"draw","sample","draw_from_seed"} and re.search(r"seed\(|SEED|replicate|\.seed\b|stream\(|\bkey\b",call))):
            hits.setdefault("candidates",[]).append(n.lineno)
    for group,lines in hits.items():
        logs[group].append(f"{p.relative_to('tests/unit')} "+",".join(map(str,sorted(set(lines)))))
for name,lines in logs.items():
    (out/(name+".txt")).write_text("\n".join(lines)+"\n")
    print(name,len(lines))
