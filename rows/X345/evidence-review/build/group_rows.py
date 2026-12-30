import numpy as np
from cleverly.targeting_curves import _shares,block_weights,check_groups,check_grid
r=np.random.default_rng(0);bad=old=tot=0
for t in range(400):
    n=int(r.integers(150,1500)); m=r.uniform(.5,2,n)
    if t%4==0: m=np.ones(n)
    if t%4==1: m=m*(r.random(n)<.8)
    grid=check_grid(None); edges=check_groups(int(r.choice([2,5,10])),grid)
    b=np.cumsum(m);a=b-m;T=b[-1:]; prev=0.
    bw=block_weights(m,grid,edges)
    for e in edges:
        s=_shares(m,a,T,e,"average"); p=_shares(m,a,T,prev,"average") if prev else np.zeros(n)
        new=(s-p>0)&(m>0); true=(np.minimum(b,e*T)-np.maximum(a,prev*T)>1e-9*T)&(m>0)
        tot+=1; bad+=(new!=true).any(); old+=(((bw[("group_effect",e)]>0)&(m>0))!=true).any(); prev=e
print("groups",tot,"today wrong",old,"with the share difference wrong",bad)
