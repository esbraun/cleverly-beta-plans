from common import *
lab=random_partition(n,5,seed=0).assignment
draw=np.array([np.random.default_rng(s).integers(n,size=n) for s in np.random.SeedSequence(0).spawn(30)])
for k in [10,16,24,50]:
 groups=[]
 for i in range(300):
  w=np.zeros(n,bool)
  for cell in range(10):
   w[r.choice(np.where(2*lab+a==cell)[0])]=True
  w[r.choice(np.where(~w)[0],k-10,replace=False)]=True
  code=draw
  cells=np.zeros((30,5,2),bool)
  cells[np.arange(30)[:,None],lab,a[code]] = False
  j,l=np.where(w[code])
  cells[j,lab[l],a[code[j,l]]]=True
  missing=(cells.sum(2)==1).any(1)
  empty=~cells.any(2).all(1)
  if np.all(empty|missing) and empty.any() and not empty.all():
   groups.append((empty.sum(),missing.sum(),(empty&missing).sum()))
   if k==10 and len(groups)==1:z=d.assign(w=w*1.)
 print(k,len(groups),groups[:1])
try:
 with warnings.catch_warnings(record=True) as logs:
  warnings.simplefilter("always")
  b=fit(z,('att',),cv_evaluation=True,n_bootstrap=30)
 q=b.bootstrap
 print(b.estimates['att'].psi,q.withheld_reason,[str(i.message) for i in logs if "replicates failed" in str(i.message)])
 print('other first failures',q.n_failed-q.n_unidentified-q.n_weightless)
except Exception as ex:print(type(ex).__name__,str(ex)[:130])