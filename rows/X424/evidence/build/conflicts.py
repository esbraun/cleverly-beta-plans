"""Compare changed line ranges within the common ancestor of each branch."""
import ast,subprocess,re
from pathlib import Path
def git(*args):
 return subprocess.check_output(['git','-C','tmle',*args],text=True)
def touched(base,tip,p):
 tree=ast.parse(git('show',base+':'+p))
 scope={}
 for n in ast.walk(tree):
    if isinstance(n,(ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef)):
        for i in range(n.lineno,n.end_lineno+1):scope[i]=n.name
 hits=set()
 for m in re.finditer(r'^@@ -(\d+)(?:,(\d+))? ',git('diff','-U0',base,*tip,'--',p),re.M):
    lo=int(m[1])
    for i in range(lo,lo+max(1,int(m[2] or 1))):
        if i in scope:hits.add(scope[i])
 return hits
for ref in ['origin/codex/x385-ratios-pairs','origin/codex/x413-repair']:
 base=git('merge-base','HEAD',ref).strip()
 print(ref,git('rev-parse',ref).strip(),'base',base)
 for p in git('diff','--name-only','HEAD','--','src','docs','tests/unit','tests/studies','tests/canonical/recorded-before.md','tests/tiers.py','tests/docs_map.py').splitlines():
    if not git('diff','--name-only',base,ref,'--',p):continue
    print(p)
    if p.endswith('.py'):
        a=touched('HEAD',[],p)
        b=touched(base,[ref],p)
        print('  build',sorted(a),'both',sorted(a&b))
        print('  branch',sorted(b))
