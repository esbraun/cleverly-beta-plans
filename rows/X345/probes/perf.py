import time,numpy as np
from cleverly.inference.influence import constant_outcome_cells as f
r=np.random.default_rng(0);n=1_000_000;y=r.gamma(2,2,n);a=r.integers(0,2,n)
t=time.time();f(y,a,np.arange(n));print("unique",time.time()-t)
t=time.time();[ (lambda v:(v==v[0]).all())(y[a==k]) for k in (0,1)];print("compare",time.time()-t)
from cleverly.inference._projection_leverage import distinct_rows
d=np.stack([np.ones((n,2)),np.tile([0,1.],(n,1)),np.tile(r.normal(size=(n,1)),(1,2))],2); w=np.ones((n,2))
for lim in (None,3):
    t=time.time();distinct_rows(d,w,np.arange(n),limit=lim);print("patterns",lim,time.time()-t)
