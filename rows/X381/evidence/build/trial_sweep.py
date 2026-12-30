"""Compare all sweep rows against the frozen trial in the same environment."""
from pathlib import Path
import sys,json,cleverly
from collections import Counter
assert Path(cleverly.__file__).resolve().is_relative_to(Path('../scratch/trial/src').resolve())
path=Path(__file__).with_name('comparison.py')
s=path.read_text()
s=s[s.index('p=Path(__file__)'):s.index(' sys.exit()')].replace(' probe(p/\'third/ordinary3.py\',folder/(\'ord_\'+tree),0,1)',' tree="trial"')
sys.argv=[str(path),'fits']
exec('import numpy as np\n'+s)
counts=Counter()
for part in ('s','m'):
 t,a,b=(json.loads((folder/f'{part}_{v}.json').read_text()) for v in ('trial','base','new'))
 assert t.keys()==b.keys()
 for key in b:
  for name,y in b[key].items():
   x=a[key][name.replace('new','old')]
   counts['compared']+=1
   if t[key][name]!=y:
    counts['differs from trial']+=1
    if counts['differs from trial']<4:print(key,name,t[key][name][:3],y[:3])
   if name.startswith('shift') and x[3]:
    for j,(u,v) in enumerate(zip(x[3],y[3])):
     if u[2:]!=v[2:]:counts[('pair' if j==6 else 'own',tuple(u[2:]),tuple(v[2:]))]+=1
   if x[0]=='supported' and y[0]=='experimental':
    print('lost',key,name,[(j,u[2:],v[2:]) for j,(u,v) in enumerate(zip(x[3],y[3])) if u[2:]!=v[2:]])
print(counts)
