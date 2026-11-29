import numpy as np
from pop import ex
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
