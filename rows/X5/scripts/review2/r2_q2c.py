import numpy as np, pop
from pop import ex, lg
deltas=[0.5,2.0]
def damped(off,C,y,w,iters=200,tol=1e-14):
    beta=np.zeros(C.shape[1])
    def loss(b):
        eta=off+C@b; return -np.sum(w*(y*eta-np.logaddexp(0,eta)))
    for _ in range(iters):
        mu=ex(off+C@beta); sc=C.T@(w*(y-mu))
        if np.max(np.abs(sc))<tol: break
        J=(C*(w*mu*(1-mu))[:,None]).T@C; st=np.linalg.lstsq(J,sc,rcond=1e-12)[0]
        s=1.0; l0=loss(beta)
        while loss(beta+s*st)>l0 and s>1e-8: s/=2
        beta=beta+s*st
    return beta
L=pop.law_S("S"); nu0=L.truth
s0=pop.ipsi_effects(pop.ipsi_fit(L,nu0,deltas),deltas)
pop.tilt=damped; pop.GITER=200
for k in (2.0,-3.0):
    nu={a:b.copy() for a,b in nu0.items()}
    for a in (0,1): nu["Q"][:,a]=ex(lg(nu0["Q"][:,a])+k*(2*a-1))
    est=pop.ipsi_fit(L,nu,deltas,max_iter=100); e=pop.ipsi_effects(est,deltas)
    print(f"damped Newton, q logit {k:+.1f}(2a-1): passes {est['_iter']} max|score| {est['_score']:.1e} max|bias| {max(abs(e[x]-s0[x]) for x in e):.2e}", flush=True)
