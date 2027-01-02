"""List shared definitions, including nested functions, using the fork of each branch."""
import ast
from subprocess import check_output
from pathlib import Path
def git(*args):
    return check_output(["git","-C","tmle",*args],text=True).strip()
def definitions(s):
    found={}
    def visit(node,prefix):
        if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)):
            prefix=prefix+node.name
            contents=node.body if isinstance(node,ast.ClassDef) else [node]
            found[prefix]=[ast.dump(n) for n in contents if n is node or not isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))]
            prefix+="."
        for n in ast.iter_child_nodes(node): visit(n,prefix)
    visit(ast.parse(s),"")
    return found
def changed(a,b):
    left,right=definitions(a),definitions(b)
    return {k for k in left.keys()|right.keys() if left.get(k)!=right.get(k)}
paths=["src","docs","tests/unit","tests/studies","tests/canonical/recorded-before.md","tests/tiers.py","tests/docs_map.py"]
files=git("diff","--name-only","HEAD","--",*paths).splitlines()
ours={}
for p in files:
    if p.endswith(".py"):
        old=git("show","HEAD:"+p) if (Path("base")/p).exists() else ""
        ours[p]=changed(old,(Path("tmle")/p).read_text())
        print(p,sorted(ours[p]),flush=True)
for name in ("codex/x385-ratios-pairs","codex/x413-part3"):
    rev=git("rev-parse","origin/"+name)
    fork=git("merge-base",rev,"HEAD")
    print(name,rev,fork,flush=True)
    for p in git("diff","--name-only",fork,rev,"--",*files).splitlines():
        print(p,flush=True)
        if p in ours:
            theirs=changed(git("show",fork+":"+p),git("show",rev+":"+p))
            print("common",sorted(ours[p]&theirs),flush=True)
