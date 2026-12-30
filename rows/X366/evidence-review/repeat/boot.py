from common import *
from cleverly.estimators.serialize import dumps,loads
from cleverly.inference.bootstrap import bootstrap_band
import inspect
print(inspect.signature(bootstrap_band))
idx=np.array([t for _,t in random_partition(n,10,seed=0)])
draw=np.array([np.random.default_rng(s).integers(n,size=n) for s in np.random.SeedSequence(0).spawn(30)])
for k in [12,16,24,50]:
 counts=np.zeros(31,int); cases={}
 for j in range(500):
  w=np.zeros(n); w[idx[:,j%30]]=1
  w[r.choice(np.where(w==0)[0],k-10,replace=False)]=1
  m=w[draw[:,idx]].any(2).all(1).sum()
  counts[m]+=1; cases.setdefault(m,w)
 print(k,counts[:4])
 if k!=12: continue
 for m in [0,1,2]:
  for B in ([0,30] if m==0 else [30]):
   with warnings.catch_warnings(record=True) as logs:
    warnings.simplefilter('always')
    b=fit(d.assign(w=cases[m]),('ey_obs',),cv_evaluation=True,n_folds=10,n_bootstrap=B)
   v=b.estimates['ey_obs']
   print(m,B,v.psi,v.ci,v.inference,v.support.label,[str(l.message)[:210] for l in logs if 'replicates failed' in str(l.message)])
   if not B: continue
   b=loads(dumps(b)); q=b.bootstrap
   print(q.n_failed,getattr(q,'n_weightless',0),q.withheld_reason,q.interval('ey_obs').ci)
   for e in (b.estimates['ey_obs'],b.contrast(lambda x:x[0]*2,['ey_obs'])):
    print(e.ci,vars(e.bootstrap) if hasattr(e.bootstrap,'__dict__') else e.bootstrap)
   print([l for l in str(b.summary()).splitlines() if 'boot' in l.lower() or 'withheld' in l.lower()][:5])