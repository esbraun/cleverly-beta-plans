import numpy as np
from tests.studies import few_cluster_point_laws as L
from tests.studies import few_cluster_point_estimands as P
from collections import defaultdict
keys=defaultdict(set)
for name,opt,j in P.keys():
 if name in L.LAWS and L.LAWS[name].treatment!="dose" and not L.LAWS[name].strata:keys[name].add(j)
for k in sorted(keys):
 reps=100000 if k=="unequal_share" else 5000
 f=L.draw(k,reps,345)
 for arm in L.LAWS[k].arms:
  a=f.A.to_numpy()==arm
  y=f.Y.to_numpy()
  group=f.cluster.to_numpy()
  z=np.array([np.bincount(group[a&(y==v)],minlength=reps)==0 for v in [0,1]])
  x=z.mean(axis=1)
  u=z.all(axis=0).mean()
  for j in sorted(keys[k]):
   p=sum(x**j)-2*u**j
   if p>1e-9 or (k=="unequal_share" and j==10):print(k,arm,j,reps,"%.5g %.5g"%(p,p*3000))
