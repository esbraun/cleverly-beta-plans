"""One digest per test module: module doc, then each test's name, docstring head and checks."""
import ast,glob,os,sys
sys.path.insert(0,'.')
from tests import tiers
from pathlib import Path
tot={}
def checks(fn,src):
    out=[]
    for x in ast.walk(fn):
        if isinstance(x,ast.Assert): out.append(ast.unparse(x.test)[:150])
        elif isinstance(x,ast.With) and any('raises' in ast.unparse(i) or 'warns' in ast.unparse(i) for i in x.items): out.append('with '+', '.join(ast.unparse(i)[:130] for i in x.items))
        elif isinstance(x,ast.Expr) and isinstance(x.value,ast.Call) and 'assert' in ast.unparse(x.value.func): out.append(ast.unparse(x.value)[:130])
    return out[:8]
for f in sorted(glob.glob('tests/unit/test_*.py')+glob.glob('tests/e2e/test_*.py')):
    s=open(f).read();t=ast.parse(s);L=['## '+f+' ['+tiers.tier_of(Path(f).resolve())+'] '+((ast.get_docstring(t) or '').split('\n\n')[0][:300]).replace('\n',' ')]
    for n in ast.walk(t):
        if isinstance(n,ast.FunctionDef) and n.name.startswith('test'):
            d=(ast.get_docstring(n) or '').split('\n\n')[0].replace('\n',' ')[:180]
            L.append(f'- L{n.lineno} {n.name}'+(f': {d}' if d else ''));L+=['    '+c for c in checks(n,s)]
    o='\n'.join(L);open('/tmp/digest/'+os.path.basename(f)[5:-3]+'.txt','w').write(o);k=tiers.tier_of(Path(f).resolve());tot[k]=tot.get(k,0)+len(o)
print({k:round(v/3.5e6,2) for k,v in tot.items()})
