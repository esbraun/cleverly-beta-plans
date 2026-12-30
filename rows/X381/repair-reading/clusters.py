from common import *
out={}
for j in (40,80,400):
 one=frame(pattern(30,0.,1.),seed=5)
 d=pd.concat([one]*j,ignore_index=True).assign(psu=np.repeat(np.arange(j),30))
 for change in (0,1):
  d.loc[0,'W']+=change*1e-4
  for z,Z in enumerate((-d.S,d.W)):
   for s in SCALES:
    k=f'{j}-{change}-{z}-{s}'
    try:
     a=assess(d.assign(Z=Z),s,cluster='psu')
     out[k]=[a.status,[v for _,_,r in a.rows() for v in (r.psi,r.plugin_std_error)]]
    except Exception as e: print(k,type(e).__name__,str(e)[:70])
import json
Path(f'scratch/{tree}.json').write_text(json.dumps(out))
print(len(out),set(v[0] for v in out.values()))
if tree=='tmle':
 b=json.loads(Path('scratch/base.json').read_text())
 for c in ('0','1'):
  keys=[k for k in b if k.split('-')[1]==c and k in out]
  print(c,len(keys),sum(b[k][0]!=out[k][0] for k in keys),np.max([np.abs(np.subtract(b[k][1],out[k][1])) for k in keys],axis=0))
