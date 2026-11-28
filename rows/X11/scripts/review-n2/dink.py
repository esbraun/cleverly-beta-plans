import numpy as np
from scipy.optimize import brentq
rng=np.random.default_rng(3)
def inner(c):  # max over simplex of sum c_a pi_a^2
    return c.max() if c.max()>=0 else 1/np.sum(1/c)
def inner_anypos(c):  # plan wording: "any positive coefficient makes its vertex the maximizer" (first positive)
    pos=np.where(c>0)[0]; return c[pos[0]] if len(pos) else 1/np.sum(1/c)
worst=0; wrong=0
for t in range(300):
    m=2; K=rng.integers(2,4); p=rng.dirichlet(np.ones(m))
    r=1/rng.uniform(.1,.9,(m,K)); gs=rng.uniform(.1,.9,(m,K)); gs/=gs.sum(1,keepdims=True)
    r=np.maximum(r,1/gs)  # Jensen: r_a >= 1/g_s
    F=lambda lam: sum(p[i]*inner(r[i]-lam/gs[i]) for i in range(m))
    lam=brentq(F,1e-9,1e3)
    # brute force over per-cell regimes on a grid (K=2) / random (K=3)
    best=0
    for _ in range(4000):
        pis=[rng.dirichlet(np.ones(K)*rng.choice([.05,1])) for i in range(m)]
        N=sum(p[i]*(pis[i]**2*r[i]).sum() for i in range(m)); D=sum(p[i]*(pis[i]**2/gs[i]).sum() for i in range(m))
        best=max(best,N/D)
    worst=max(worst,best-lam)
    F2=lambda lam: sum(p[i]*inner_anypos(r[i]-lam/gs[i]) for i in range(m))
    try: wrong+= abs(brentq(F2,1e-9,1e3)-lam)>1e-6
    except Exception: wrong+=1
print("max(brute-force ratio - Dinkelbach lambda*):",worst," (<=0 means Dinkelbach is the sup)")
print("instances where 'any positive vertex' wording gives a different lambda*:",wrong,"of 300")
