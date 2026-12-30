"""How often a random split of n=100 with N rows of weight has a weightless fold and every other fold identifies its update."""
import numpy as np
r=np.random.default_rng(1); B=40000; n=100
for V in (5,10):
  for N in (8,12,16,20,30,40):
    out={}
    f=np.argsort(r.random((B,n)),1)[:,:N]%V; A=np.arange(N)%2
    c=np.stack([((f==v)&(A==0)).sum(1) for v in range(V)],1); t=np.stack([((f==v)&(A==1)).sum(1) for v in range(V)],1); e=(c+t==0)
    ok2=(((c>0)&(t>0))|e).all(1)&e.any(1); em=((c+t>=2)|e).all(1)&e.any(1)
    print('V',V,'N',N,'any empty %.4f'%e.any(1).mean(),'two-arm model reaches the interval %.4f'%ok2.mean(),'of these with every arm >=2 rows %.4f'%(ok2&(((c>1)&(t>1))|e).all(1)).mean(),'one-modifier projection %.4f'%em.mean())
