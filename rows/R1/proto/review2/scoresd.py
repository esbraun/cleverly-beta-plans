# Per-coordinate SD of the population Riesz score (bt_k(X) alpha0(X) - bt_k(X*)) for unit-second-moment
# cosine-tensor columns (J=4), law NA, both arms: the noise level the scalar penalty is compared with.
import os, numpy as np
os.chdir('/home/user/cleverly-beta-plans/rows/R1/proto/rev2')
exec(open('cosine.py').read().split("for law in")[0])
g1=ex(LAWS["NA"][0]())
T=np.einsum('ni,nj->nij',cosb(u1,4),cosb(u2,4)).reshape(len(u1),-1); q=np.column_stack([np.ones(len(u1))]+[T*(W3==l)[:,None] for l in (0,1)])
for arm,pa in ((1,g1),(0,1-g1)):
    s=np.sqrt(np.sum((pw*pa)[:,None]*q**2,0)); bt=q/s   # cell * q scaled on the moment rows (all rows)
    # score at alpha0 = cell/pa: E over A: with prob pa, bt*(1/pa) - bt ; with prob 1-pa, 0 - bt
    m1=np.sum(pw[:,None]*(pa[:,None]*(bt/pa[:,None]-bt)**2+(1-pa)[:,None]*bt**2),0)
    print(f"arm {arm}: score SD per column min={np.sqrt(m1).min():.2f} median={np.median(np.sqrt(m1)):.2f} max={np.sqrt(m1).max():.2f}")
