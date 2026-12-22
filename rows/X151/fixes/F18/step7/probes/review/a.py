import numpy as np,glob,sys,os,pickle
from pathlib import Path
import tests.studies.sparse_arm_support as T
S=os.environ['S']
data={}
for c in T.CELLS:
    fs=sorted(glob.glob(f'{S}/allu/**/{c.name}/*.npz',recursive=True),key=lambda p:Path(p).name)
    if not fs: print('none',c.name); continue
    zs=[dict(np.load(f)) for f in fs]
    data[c.name]={k:np.concatenate([z[k] for z in zs]) for k in ('reps','errors',*T.FIELDS)}
    r=data[c.name]['reps']; assert (r==np.arange(c.R if hasattr(c,'R') else len(r))).all(),(c.name,len(r))
pickle.dump(data,open(f'{S}/ir/d.pkl','wb'))
print(sum(len(d['reps']) for d in data.values()))
print(T.FIELDS)
for c in T.CELLS:
    raw=data[c.name]
    for e in c.estimands:
        z=T.arrays(c,raw,e); F=c.floor(e)
        fin=(z['raw_ic']==1)&np.isfinite(z['c_lab'])&np.isfinite(z['c_fac'])
        lab=z['lab']==1; out=z['outranked']==1; b=z['c_lab']<F
        conc=z['c_fac']<2
        s=T.safety(c,e,z)
        bad=fin&(((b|conc)&~(lab|out))|(~b&~conc&lab))
        unf=int((~fin).sum()); 
        near=np.sort(z['c_fac'][fin&~b])[:1]
        if s['mismatches'] or bad.sum() or unf or (conc&fin).sum() or 'W' in c.name or c.name=='C4' or (raw['errors']!='').any():
            print(c.name,e,'F',F,'mism',s['mismatches'],'two-part bad',bad.sum(),'unchecked',unf,'conc',(conc&fin).sum(),'conc&above',(conc&fin&~b).sum(),'above',(fin&~b).sum(),'min c_fac above',near,'err',(raw['errors']!='').sum())
