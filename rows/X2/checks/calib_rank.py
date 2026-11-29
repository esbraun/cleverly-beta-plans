import numpy as np
from scipy.linalg import hadamard
rng=np.random.default_rng(5)
for L,R in ((4,8),(15,16),(30,32)):
    J=2*L; psu=np.repeat(np.arange(J),10); n=psu.size
    w=rng.uniform(.5,2,n); x=rng.binomial(1,.4,n); pop=np.array([0.6,0.4])*w.sum()
    H=hadamard(R)[:,1:L+1]
    base=np.empty((n,R))
    for r in range(R):
        for h in range(L):
            s=H[r,h]; base[psu==2*h,r]=1+s; base[psu==2*h+1,r]=1-s
    Wr=w[:,None]*base
    def ps(v):  # post-stratify to pop
        out=v.copy()
        for k in (0,1): out[x==k]*=pop[k]/v[x==k].sum()
        return out
    Wc=np.column_stack([ps(Wr[:,r]) for r in range(R)])
    agg=lambda M: np.vstack([M[psu==j].sum(0) for j in range(J)])
    rk=lambda M: np.linalg.matrix_rank(M,tol=1e-5*np.abs(M).max())
    print(L,R,'uncal rows',rk(Wr)-1,'uncal psu',rk(agg(Wr))-1,'cal rows',rk(Wc)-1,'cal psu',rk(agg(Wc))-1)
