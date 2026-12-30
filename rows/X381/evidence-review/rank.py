from both import *
from cleverly import _pooled_targeting as pt
for v in (1e-5,.01):
 counts=np.zeros((4,3),int)
 for seed in range(30):
  d=frame(pattern(240,0.,1.),seed=seed)
  s=.15+.25*d.W.to_numpy()
  old,trial=versions(d.assign(S=s),"log_ratio",cross_fit=True,n_folds=3)
  for j,(fn,tol) in enumerate([(old,1e-10),(trial,1e-10),(trial,1e-9),(trial,1e-11)]):
   pt.TARGETING_SPAN_RTOL=tol
   try:
    a=fn(S=s,Z=s+v)
    counts[j,int(a.status!="supported")]+=1
    if v==1e-5 and seed in (21,26):print(seed,j,a.status,a.span["rank"],round(a[B].psi,6),round(a[B].plugin_std_error,6),flush=True)
   except Exception as err:
    counts[j,2]+=1
    if v==1e-5:print(seed,j,str(err)[:110],flush=True)
   finally:pt.TARGETING_SPAN_RTOL=1e-10
 print(v,counts.tolist(),flush=True)
