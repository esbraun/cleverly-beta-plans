import glob,runpy,sys,contextlib,io
from pathlib import Path
import numpy as np
from scipy.stats import t
base=Path('plans/rows/X369/probes')
sys.stdout=open('scratch/cells.txt','w',newline='\n')
root=base/'library-ties'
expect=set()
for v in ('main','held'):
 for law in ('same','apart','modified','tie'):
  for j,m in [(30,100),(100,50)]:
   for k in range(2 if v=='main' else (10 if j==30 else 12)//(1 if law in ('same','apart') else 2)):
    name=f'{v}-{law}-{j}-{36900+k}.txt';expect.add(name)
    a=np.loadtxt(root/name)
    assert a.shape==(m,5) and np.isfinite(a).all()
    if v=='main':assert np.allclose(a[:,:3],np.loadtxt(root/name.replace('main','held'))[:,:3])
assert expect=={p.name for p in root.glob('*.txt')}
print(len(expect),'parts, sizes, pairs OK')
orig=glob.glob
glob.glob=lambda s:[Path(f).as_posix() for f in orig(s)]
sys.argv=['read_library.py',root.as_posix()]
with contextlib.redirect_stdout(io.StringIO()) as out: d=runpy.run_path(str(base/'read_library.py'))
print(out.getvalue());assert out.getvalue().strip()==(base/'output-library-ties.txt').read_text().strip()
for (law,j,v),parts in sorted(d['parts'].items()):
 a=np.vstack(parts); q=np.where(a[:,1]>0,t.ppf(.975,np.maximum(a[:,1],1)),1.95996)
 c=(abs(a[:,0])<a[:,3]*q)
 print(law,j,v,c.sum(),len(c),round(c.std()/len(c)**.5,5))
