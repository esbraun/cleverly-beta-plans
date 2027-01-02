"""Compare edited functions only, relative to each branch's own fork."""
import ast,subprocess
from pathlib import Path
def git(*args):
    return subprocess.check_output(['git',*args],text=True).strip()
def functions(s):
    tree=ast.parse(s)
    out={}
    def visit(scope,prefix):
        for item in scope.body:
            if isinstance(item,ast.ClassDef):
                visit(item,prefix+item.name+'.')
            elif isinstance(item,(ast.FunctionDef,ast.AsyncFunctionDef)):
                out[prefix+item.name]=(item.lineno,ast.dump(item))
    visit(tree,'')
    return out
def changes(path,start,end):
    def read(ref):
        if not ref:return functions(Path(path).read_text())
        return functions(git("show",ref+":"+path)+"\n")
    a,b=read(start),read(end)
    return {k:b.get(k,(0,))[0] for k in a.keys()|b.keys() if a.get(k,(0,None))[1]!=b.get(k,(0,None))[1]}
paths=git("diff","--name-only","HEAD","--","src","tests/unit/test_constant_level.py","tests/unit/test_level_bound.py").splitlines()
ours={p:changes(p,"HEAD",None) for p in paths}
for path,d in ours.items():print(path,*sorted(d.items()))
for branch in ["origin/codex/x413-part3","origin/codex/x424"]:
    fork=git('merge-base','HEAD',branch)
    print(branch,git('rev-parse',branch),fork)
    for p in git('diff','--name-only',fork,branch,'--',*paths).splitlines():
        print(p,sorted(ours[p].keys() & changes(p,fork,branch).keys()))
