import numpy as np
r=np.random.default_rng(81)
for n,V,k in [(10,5,4),(10,5,8),(100,5,4),(100,5,8),(100,5,20),(100,5,50)]:
 hit=ok=0
 for j in range(10000):
  ix=r.choice(n,k,False); a=r.integers(2,size=k)
  t=np.bincount(ix//(n//V)*2+a,minlength=2*V).reshape(V,2)
  occ=t[t.sum(1)>0]
  ok+=int(len(occ)<V and len(occ)>=2)
  hit+=int(2<=len(occ)<V and np.all(occ==1))
 print(n,k,hit,ok)
