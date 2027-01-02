"""Compare changed Python functions relative to each shared ancestor."""
import ast,subprocess
from pathlib import Path
def git(*args):
    return subprocess.check_output(["git","-C","tmle",*args],text=True)
def functions(path,rev):
    source=git("show",rev+":"+path) if rev else (Path("tmle")/path).read_text()
    return {n.name:ast.dump(n) for n in ast.walk(ast.parse(source)) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
for name in ["codex/x385-ratios-pairs","codex/x413-part3"]:
    ref="origin/"+name
    fork=git("merge-base","HEAD",ref).strip()
    print(name,git("rev-parse",ref).strip(),"fork",fork)
    paths=git("diff","--name-only","HEAD","--","src/cleverly","tests/unit/test_policy_ratio_interval.py").splitlines()
    for path in paths:
        if not git("diff","--name-only",fork,ref,"--",path):continue
        def changed(a,b):
            return {k for k in set(a)|set(b) if a.get(k)!=b.get(k)}
        own=changed(functions(path,"HEAD"),functions(path,None))
        other=changed(functions(path,fork),functions(path,ref))
        print(path,"ours",sorted(own),"overlap",sorted(own&other))
