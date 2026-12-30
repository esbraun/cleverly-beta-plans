from common import *
from cleverly.inference.bootstrap import bootstrap_band
from cleverly.estimators.serialize import dumps,loads
exec(open('scratch/boot.py').read().split("print(inspect")[0])
idx=np.array([t for _,t in random_partition(n,10,seed=0)])
draw=np.array([np.random.default_rng(s).integers(n,size=n) for s in np.random.SeedSequence(0).spawn(30)])
class Fail(TMLE):
 def _nuisances(self,data,*args,**kwargs):
  if data.n and len(np.unique(data.outcome))<n: raise ArithmeticError("unrelated nuisance failure")
  return super()._nuisances(data,*args,**kwargs)
cases={}
for j in range(500):
 w=np.zeros(n); w[idx[:,j%30]]=1
 w[r.choice(np.where(w==0)[0],2,replace=False)]=1
 m=w[draw[:,idx]].any(2).all(1).sum()
 cases.setdefault(m,w)
for cls,m in [(TMLE,0),(TMLE,1),(TMLE,2),(Fail,2),(Fail,30)]:
 try:
  if sys.argv[1]=='base' and cls==TMLE: continue
  w=cases[m] if m<30 else np.ones(n)
  with warnings.catch_warnings(record=True) as logs:
   warnings.simplefilter("always")
   b=fit(d.assign(w=w),('ey_obs',),cls=cls,cv_evaluation=True,n_folds=10,n_bootstrap=30)
  print(cls.__name__,m,[str(l.message) for l in logs if 'replicates failed' in str(l.message)])
  if cls==TMLE:b=loads(dumps(b))
  q=b.bootstrap; e=b.estimates['ey_obs']
  for z in (e,b.contrast(lambda x:x[0]*2,['ey_obs'])):
   a1=z.bootstrap
   print(a1.n_failed,a1.n_replicates,a1.ci,a1.withheld,a1.withheld_reason,a1.support.label)
  print('band',bootstrap_band(q,{'ey_obs':e.psi},{'ey_obs':e.std_error},alpha=.05))
 except Exception as ex: print(type(ex).__name__,str(ex)[:170])