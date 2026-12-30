import numpy as np, cand
from cand import L, SYM, fitted
def transport(d):
    """T = V # W^-1 in the basis where the pull is the identity; eigenvalues of T held at d**-.5."""
    def f(V,P,T):
        W = fitted(V,P,T); r=T.shape[0]
        eps = 1e-10*np.trace(T)/r; I=np.eye(r)
        R = cand.pw(V+eps*I,.5); F = cand.pw(W+eps*I,.5)
        _,s,Zt = np.linalg.svd(F@R)
        M = SYM((R@np.swapaxes(Zt,1,2)/s[:,None,:])@(Zt@R))
        if not d: return M, np.zeros_like(T), np.zeros_like(T)
        t,q = np.linalg.eigh(M); c=np.minimum(t,d**-.5)
        A=(q*c[:,None,:])@np.swapaxes(q,1,2)
        hit=np.flatnonzero(np.any(t>d**-.5,axis=1)); own=np.zeros_like(T); taken=np.zeros_like(T)
        for g in hit:
            S=(q[g]*(c[g]/t[g]))@q[g].T; own+= (I-S)@V[g]@(I-S); taken += V[g]-S@V[g]@S
        return A, SYM(own), SYM(taken)
    return f
for d in (0,.0025,.01,.04,.1,.25):
    cand.MODES[f"T{d}"]=(transport(d),0); cand.MODES[f"T{d}f"]=(transport(d),1.0)
