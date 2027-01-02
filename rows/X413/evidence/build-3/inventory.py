"""Find functions changed on both sides and inventory route tests from source."""
from pathlib import Path
import ast
import re
import subprocess

def git(*args):
    return subprocess.check_output(["git",*args],encoding="utf-8")

def changes(*refs):
    hunks=git("diff","-U0",*refs,"--","src")
    out=set()
    for block in hunks.split("diff --git ")[1:]:
        path=block.splitlines()[0].split(" ")[0][2:]
        if not path.endswith(".py"):
            continue
        try:
            s=git("show",refs[0]+":"+path) if refs else git("show","HEAD:"+path)
        except subprocess.CalledProcessError:
            continue
        defs=[x for x in ast.walk(ast.parse(s)) if isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef))]
        for match in re.finditer(r"^@@ -(\d+)(?:,(\d+))? ",block,re.M):
            pos=int(match[1])
            size=int(match[2] or "1")
            for node in defs:
                if node.lineno<=pos+max(0,size-1) and pos<=node.end_lineno:
                    out.add((path,node.name))
    return out

ours=changes('ed1d27b3030825a8d7ecffc60b52ed516fdbde81')
for name,ref in [("X395","30b94302"),("X396","36fb6893")]:
    print(name,*sorted(ours&changes("584db51158",ref)),sep="\n")

targets={name for _,name in ours if name.startswith("_") and len(name)>7}
public=r"\.retarget\(|\.truncation_curve\(|\.estimates\[|_exact_replay_equal|\.support\.|\.simultaneous\b|\.assess\(|\.bootstrap\b"
pattern=re.compile(public+"|"+'|'.join(map(re.escape,sorted(targets)))+r"|REVIEWED|reviewed functions")
tests=[path.name for path in Path("tests/unit").glob("test_*.py") if pattern.search(path.read_text(encoding="utf-8")) or "memory_guard" in path.name]
print(len(tests),"candidates, including the focused files and static tier")
print(*sorted(tests),sep="\n")
