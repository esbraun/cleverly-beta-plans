from common import *
import json
out={}
for seed in (5,19):
 for j in (40,80,400):
  one=frame(pattern(30,0.,1.),seed=seed)
  d=pd.concat([one]*j,ignore_index=True).assign(psu=np.repeat(np.arange(j),30))
  for shift in (0.,1e-4):
   d.loc[0,'W']+=shift
   for f in (1.,1000.,10000.):
    row=d.assign(Z=-d.S,wt=np.where(d.S,1.,f))
    for s in SCALES:
     k=str((seed,j,shift,f,s))
     try:
      q=assess(row,s,cluster='psu',weights='wt')
      out[k]=[q.status,[[v.psi,v.plugin_std_error] for _,_,v in q.rows()]]
     except Exception as e:out[k]=[str(e)[:75],None]
Path('scratch/'+tree+'clusters.json').write_text(json.dumps(out))
if tree=='tmle':
 base=json.loads(Path('scratch/baseclusters.json').read_text())
 for group in ('1.0,','1000.0,','10000.0,'):
  keys=[k for k in base if ', '+group in k]
  ok=[k for k in keys if base[k][1] and out[k][1] and out[k][0]==base[k][0]]
  for k in keys:
   if k not in ok:print(k,base[k][0],out[k][0])
  delta=np.abs([np.subtract(base[k][1],out[k][1]) for k in ok])
  if ok:print(group,len(ok),set(out[k][0] for k in ok),delta.max((0,1)),delta[:,-1].max(0))
