"""Compare changed function bodies on common source paths only."""
import ast,subprocess
from pathlib import Path
def git(*args):
    return subprocess.check_output(["git",*args],text=True).strip()
def definitions(s):
    out={}
    def visit(n,prefix):
        for x in n.body:
            if isinstance(x,(ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef)):
                name=prefix+x.name
                if isinstance(x,ast.ClassDef):
                    out[name+" (fields)"]=[ast.dump(a) for a in x.body if isinstance(a,ast.AnnAssign)]
                else:
                    out[name]=ast.dump(x)
                visit(x,name+".")
    visit(ast.parse(s),"")
    return out
def changes(file,base,end):
    before=definitions(git("show",base+":"+file))
    after=definitions(git("show",end+":"+file) if end else Path(file).read_text())
    return {k for k in before.keys()|after.keys() if before.get(k)!=after.get(k)}
for rev in ("origin/codex/x385-ratios-pairs","origin/codex/x413-part3"):
    base=git("merge-base","HEAD",rev)
    print(rev,git("rev-parse",rev),base)
    for f in git("diff","--name-only","HEAD","--","src","tests/unit","tests/studies","tests/docs_map.py","tests/tiers.py").splitlines():
        if not f.endswith(".py") or not git("diff","--name-only",base,rev,"--",f): continue
        mine=changes(f,"HEAD",None)
        other=changes(f,base,rev)
        print(f,"intersection",sorted(mine&other),"mine",sorted(mine),"other",sorted(other))
