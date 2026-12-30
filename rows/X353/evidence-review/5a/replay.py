from screen import S,K,D,E,pd,dataclasses,np
import pyarrow.parquet as pq, warnings
warnings.simplefilter('ignore')
key=name,size,j=('k2_l3_none_competing','equal40',7)
fit='ltmle_cross_fitted_known'
spec=S.S_L2
g={}
for t in pd.read_csv(D/'pilot-gates.csv.gz',chunksize=5000,low_memory=False):
 for r in t[(t.design==name)&(t.sizes==size)&(t.clusters==j)].itertuples():
  g[K.stem_of(r.fit,name,r.estimand,size,j)]=K.Gate(r.gated,r.licensed,r.heavy,r.deferred)
gate=g.__getitem__
left=K.excluded(key,spec,gate)
print('exclude',left,'stream',K.stream_of(key))
old=E.boundary_loadings
def former(*a,**kw):
 out=old(*a,**kw)
 return None if out is None else dataclasses.replace(out,loadings=out.decision)
E.boundary_loadings=former
cache=D.__class__('../scratch/former.parquet')
if cache.exists():audit=pd.read_parquet(cache)
else:
 rows=S.key_rows(key,stream=K.stream_of(key),replicates=100,requested=400,fits=(fit,),spec=spec,exclude=left)
 rows.attrs={}
 audit=S.audit_rows(rows,below=100)
 audit.to_parquet(cache)
def read(pattern,col='cell'):
 parts=[]
 for p in sorted(D.glob(pattern)):
  if 'audit' in pattern and '002' not in p.name:continue
  for b in pq.ParquetFile(p).iter_batches(8192,use_threads=False):
   t=b.to_pandas(use_threads=False)
   a=t[t[col].str.startswith(fit+'-'+name+'-')&t[col].str.endswith(f'__{size}__j{j}')]
   if len(a):parts.append(a.copy())
 return pd.concat(parts)
def compare(a,b,keys):
 a,b=[t.sort_values(keys).reset_index(drop=True) for t in (a,b)]
 print(a.shape,b.shape)
 assert (a[keys].to_numpy()==b[keys].to_numpy()).all()
 for c in b:
  if c not in a: assert b[c].isna().all();continue
  x,y=a[c],b[c]
  if y.dtype=='float64':
   n=(x.to_numpy(float).view('u8')!=y.to_numpy().view('u8')).sum()
   if n:print(c,n,'max',abs(x-y).max())
  elif not x.equals(y):print(c,((x.fillna("").astype(str)!=y.fillna("").astype(str))).sum())
 print('finished comparison')
ref=D.__class__('../scratch/ref.parquet')
if not ref.exists():read('property-audit*parquet','estimate_cell').to_parquet(ref)
b=pd.read_parquet(ref)
for t in (audit,b):print(t.trigger.value_counts(dropna=False).to_dict())
compare(audit,b,['estimate_cell','replicate'])
mom=read('property-moments*parquet')
lost=pd.read_parquet(D/'property-lost.parquet',filters=[('fit','=',fit),('design','=',name),('sizes','=',size),('clusters','=',j)])
record=read('property-looks.parquet')
from types import SimpleNamespace
spec=SimpleNamespace(fits_of=lambda d,c:(fit,),estimands=spec.estimands)
a,draws=K.replay(key,mom,lost,spec=spec,gates=gate)
print(draws,a.decision.value_counts().to_dict())
unresolved=set(a.cell)-set(a[a.decision!='open'].cell)
print('open at stop',len(unresolved))
compare(a,record,['cell','look'])
import json
key=name,size,j=('k3_l2_censored_end','equal40',14)
for t in pd.read_csv(D/'pilot-gates.csv.gz',chunksize=5000,low_memory=False):
 for r in t[(t.design==name)&(t.sizes==size)&(t.clusters==j)].itertuples():
  g[K.stem_of(r.fit,name,r.estimand,size,j)]=K.Gate(r.gated,r.licensed,r.heavy,r.deferred)
mom=read('property-moments*parquet')
lost=pd.read_parquet(D/'property-lost.parquet',filters=[('fit','=',fit),('design','=',name),('sizes','=',size),('clusters','=',j)])
record=read('property-looks.parquet')
released=frozenset(json.loads((D/'property-run.json').read_text())['resolved'])
for method in (None,K.resolution_gates,K.released_gates):
 a,draws=K.replay(key,mom,lost,spec=spec,gates=gate if method is None else method(gate,released))
 print(method and method.__name__,draws,len(a),a.decision.value_counts().to_dict())
 if method:
  compare(a,record,['cell','look'])
  assert a.decision.tolist()==record.sort_values(['cell','look']).decision.tolist() or a.sort_values(['cell','look']).decision.tolist()==record.sort_values(['cell','look']).decision.tolist()
