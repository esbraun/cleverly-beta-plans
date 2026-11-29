# BRR L=4, R=8; post-stratify each replicate on a PSU-level binary x (constant within PSU).
# Multipliers stay constant within each PSU, so row_adjusted() is False; the plan's df is the
# rank of the G x R group-multiplier matrix minus 1.
import numpy as np
from scipy.linalg import hadamard
rng=np.random.default_rng(5)
for L,R in ((4,8),(8,16),(15,16)):
    J=2*L; psu=np.repeat(np.arange(J),10); n=psu.size
    w=rng.uniform(.5,2,n)
    H=hadamard(R)[:,1:L+1]; base=np.empty((n,R))
    for r in range(R):
        for h in range(L):
            s=H[r,h]; base[psu==2*h,r]=1+s; base[psu==2*h+1,r]=1-s
    while True:
        xp=rng.binomial(1,.5,J); x=xp[psu]
        if all((base[x==k]>0).any(axis=0).all() for k in (0,1)): break
    pop=np.array([0.5,0.5])*w.sum()
    H=hadamard(R)[:,1:L+1]; base=np.empty((n,R))
    for r in range(R):
        for h in range(L):
            s=H[r,h]; base[psu==2*h,r]=1+s; base[psu==2*h+1,r]=1-s
    Wr=w[:,None]*base
    def ps(v):
        out=v.copy()
        for k in (0,1): out[x==k]*=pop[k]/v[x==k].sum()
        return out
    Wc=np.column_stack([ps(Wr[:,r]) for r in range(R)])
    m=Wc/w[:,None]
    rowadj=max(np.ptp(m[psu==j],axis=0).max() for j in range(J))
    G=np.vstack([m[psu==j][0] for j in range(J)])
    rk=lambda M: np.linalg.matrix_rank(M,tol=1e-5*np.abs(M).max())
    Gu=np.vstack([base[psu==j][0] for j in range(J)])
    print(f"L={L} R={R} max within-PSU multiplier spread {rowadj:.1e}  df uncal {rk(Gu)-1}  df cal (plan rule) {rk(G)-1}  zero-pattern-indicator rank-1 {rk((G==0).astype(float))-1}")
