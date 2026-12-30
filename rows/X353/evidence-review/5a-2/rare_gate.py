import warnings,dataclasses,numpy as np
from tests.studies import outcome_floor_targeting as s
from cleverly.longitudinal import estimator as e
warnings.simplefilter('ignore')
ship=e.boundary_loadings
def former(*a,**kw):
 x=ship(*a,**kw)
 return dataclasses.replace(x,loadings=x.decision) if x else x
name='hazard_fitted'
cell=s.CELLS[name]
print(cell.gated,cell.kept,flush=True)
hits=[]
for i in range(100):
 f=cell.law.draw(cell.n,s.sample_rng(name,i))
 counts=np.diff(f.groupby('a')[[f'y{k}' for k in range(1,7)]].sum().values,axis=1)
 if not (counts==0).any(): continue
 hits.append(i)
 results=[]
 print(i,counts,flush=True)
 for fn in [former,ship]:
  e.boundary_loadings=fn
  x=cell.law.fit(f,s.AUTO)
  results.append(x.estimates)
  if len(hits)<=2: print(fn.__name__,x.estimates['ey0_t6'],x.estimates['ey1_t6'],flush=True)
 for target in cell.gated:
  a,b=[r[target] for r in results]
  if a[1]!=b[1]: print('moved',target,a[4],b[4],a[2]<=cell.truths[target]<=a[3],b[2]<=cell.truths[target]<=b[3])
print('candidates',hits)
