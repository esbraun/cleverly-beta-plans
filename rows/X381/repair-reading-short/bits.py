from common import *
import pickle, warnings, collections
warnings.filterwarnings('ignore')
raw=ec._pair_lost
def spy(*x):
 v=raw(*x)
 seen.append(v)
 return v
ec._pair_lost=spy
out={}
for scale in SCALES:
 for design in ('rows','cluster','wt','both','jk'):
  d=frame(pattern(600,0.,1.),seed=381)
  kw={}
  if design in ('cluster','both'):kw['cluster']='psu'
  if design in ('wt','both','jk'):
   kw['weights']='wt'
   d['wt']=np.where(np.arange(len(d))%31==0,1000.,1.)
  if design=='jk':
   from common import _jk1
   d['wt']=1.
   reps=pd.DataFrame(_jk1(d.psu.to_numpy()//4),columns=list('abcdefghij'))
   d=pd.concat([d,reps],axis=1)
   kw['replicates']=ReplicateDesign(tuple(reps),'JK1')
  for unit in (1.,1e-25):
   s=unit*(.2+.3*d.W)
   for tag,z in [('affine',-s),('distinct',unit*d.S),('close',s+unit*1e-12*d.S),('offset',s+unit*.1)]:
    seen=[]
    try:
     q=assess(d.assign(S=s,Z=z),scale,**kw)
     val=('ok',pickle.dumps(q,5))
    except Exception as e:val=(type(e).__name__,str(e))
    k=scale,design,unit,tag
    out[k]=seen,val
    print(k,seen,val[0],len(val[1]) if val[0]=='ok' else val[1][:70])
print(collections.Counter((bool(s),v[0]) for s,v in out.values()))
p=Path('scratch/bits.pkl')
if tree=='parent':p.write_bytes(pickle.dumps(out))
else:
 base=pickle.loads(p.read_bytes())
 print('byte differences', [k for k in out if pickle.dumps(out[k])!=pickle.dumps(base[k])])

