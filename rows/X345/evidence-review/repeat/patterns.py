from types import SimpleNamespace
import numpy as np
from importlib import import_module
T=import_module('cleverly.estimators.tmle')
g=np.random.default_rng(345)
read=T._coefficients_on_constant_cells
orig=T.distinct_rows
counts=np.zeros(4,int)
for i in range(500):
 m=g.integers(2,8)
 x=np.repeat(np.arange(m),6)
 d=np.stack([np.ones_like(x),x],1)
 d=np.stack([d,d],1)
 w=(g.random((m,2))<.4).astype(float)
 if i%5==0:w=np.array([[1.,0.],[1.,0.]]+[[0.,0.]]*(m-2))
 w=w[x]
 pos=g.permutation(len(x))
 a=np.tile([0,0,0,1,1,1],m)[pos]
 y=g.integers(2,size=len(a)).astype(float)
 y[(x[pos]==0)&(a==0)]=.3
 keep=g.random(len(a))>.1
 keep[x[pos]<2]=True
 def run(early=False,k=2):
  on=keep&(np.any(w[pos]>0,axis=1) if early else True)
  T.distinct_rows=lambda d,w,s,limit:orig(d,w,s,limit=k)
  try:return read(y,a,keep,on,positions=pos,msm=SimpleNamespace(design=d,weights=w,arms=(0,1)),contrast=None)
  finally:T.distinct_rows=orig
 ref=run(k=None)
 counts+=[bool(ref),run(True)!=ref,run()!=ref,run(True,1)!=ref]
print(counts)
