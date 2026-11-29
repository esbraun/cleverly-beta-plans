# JKn (n_h=2, R=2L, each PSU deleted once, partner doubled); each replicate post-stratified on a
# PSU-level binary x. Plan rule: rank of G x R group multipliers - 1. Structural: rank of the
# zero-indicator pattern - 1 (here not the right count, see output), and survey-style row rank.
import numpy as np
rng=np.random.default_rng(11)
for L in (4,8,15):
    J=2*L; psu=np.repeat(np.arange(J),10); n=psu.size; w=rng.uniform(.5,2,n)
    R=2*L; base=np.ones((n,R))
    for h in range(L):
        for j in range(2):
            r=2*h+j; base[psu==2*h+j,r]=0; base[psu==2*h+1-j,r]=2
    xp=np.tile([0,1],L); rng.shuffle(xp); x=xp[psu]
    pop=np.array([.5,.5])*w.sum()
    def ps(v):
        out=v.copy()
        for k in (0,1): out[x==k]*=pop[k]/v[x==k].sum()
        return out
    m=np.column_stack([ps(w*base[:,r]) for r in range(R)])/w[:,None]
    spread=max(np.ptp(m[psu==j],axis=0).max() for j in range(J))
    G=np.vstack([m[psu==j][0] for j in range(J)]); Gu=np.vstack([base[psu==j][0] for j in range(J)])
    rk=lambda M: np.linalg.matrix_rank(M,tol=1e-5*np.abs(M).max())
    print(f"JKn L={L} R={R} within-PSU spread {spread:.1e}  df uncal {rk(Gu)-1}  df cal (plan rule) {rk(G)-1}")
