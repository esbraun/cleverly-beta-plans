"""Wraps `correct` so that one fit yields every candidate's SE, df and unestimable share."""
import contextlib, warnings
import numpy as np
from cleverly.inference import _projection_leverage as L
from cleverly.inference.cluster import influence_variance
from cleverly.inference import influence as I
from cleverly import effect_curves as EC
warnings.simplefilter("ignore")
real_correct, real_roots = L.correct, L._unit_roots
SYM = L._symmetric
def pw(M, e, tol=0.0):
    v, q = np.linalg.eigh(SYM(M)); k = v > np.maximum(tol, 0)
    return L._power(v, q, k, e)
def fitted(V, P, T):
    c = P @ V
    return SYM(V - c - np.swapaxes(c,1,2) + P @ T @ np.swapaxes(P,1,2))
STATS = []
def stats(V, P, T):
    W = fitted(V,P,T); A = real_roots(V,P,T)[0]
    n = np.linalg.norm(A,2,axis=(1,2)); g = int(np.argmax(n))
    ev = np.linalg.eigvals(A[g]).real
    h = np.linalg.eigvalsh(SYM(P))[:, -1]
    STATS.append(dict(norm=n[g], eig=ev.max(), h=h.max(), hg=h[g], vmin=np.linalg.eigvalsh(V[g])[0], wmin=np.linalg.eigvalsh(W[g])[0], vmax=np.linalg.eigvalsh(V[g])[-1], T=np.linalg.cond(T)))
    return real_roots(V,P,T)
def none(V,P,T):
    return np.broadcast_to(np.eye(T.shape[0]), V.shape).copy(), np.zeros_like(T), np.zeros_like(T)
def shrink(d):
    # W + d V: every eigenvalue of A at most d**-.5
    def f(V,P,T):
        W = fitted(V,P,T)
        top = np.linalg.eigvalsh(V)[:, -1:]
        W2 = SYM(W + d*V)
        v,q = np.linalg.eigh(W2); keep = v > L.ZERO_VARIANCE*np.maximum(top, 1e-300)
        h,i = L._power(v,q,keep,.5), L._power(v,q,keep,-.5)
        A = h @ pw(i@V@i, .5) @ i
        lost = V - A@W@np.swapaxes(A,1,2)
        s = SYM(lost.sum(0)); return A, s, s
    return f
def drop(d):
    # directions of the pencil (W, V) with W/V < d count as set by the unit alone
    def f(V,P,T):
        W = fitted(V,P,T); out = np.zeros_like(V); own=np.zeros_like(T)
        for g in range(V.shape[0]):
            v,q = np.linalg.eigh(V[g]); k = v > 1e-14*max(v[-1],1e-300)
            if not k.any(): continue
            R = q[:,k]*np.sqrt(v[k]); Ri = (q[:,k]/np.sqrt(v[k])).T
            s,u = np.linalg.eigh(SYM(Ri@W[g]@Ri.T)); on = s>d
            # A = R u diag(s^-1/2) u' R^-1 (the principal root on the range of V)
            A = R@(u*np.where(on, 1/np.sqrt(np.where(on,s,1)),0))@u.T@Ri
            out[g]=A; own += R@(u*(~on))@u.T@R.T
        return out, own, own
    return f
def capd(d):
    # same pencil, factor held at d**-.5
    def f(V,P,T):
        W = fitted(V,P,T); out = np.zeros_like(V); own=np.zeros_like(T)
        for g in range(V.shape[0]):
            v,q = np.linalg.eigh(V[g]); k = v > 1e-14*max(v[-1],1e-300)
            if not k.any(): continue
            R = q[:,k]*np.sqrt(v[k]); Ri = (q[:,k]/np.sqrt(v[k])).T
            s,u = np.linalg.eigh(SYM(Ri@W[g]@Ri.T)); c=np.maximum(s,d)
            A = R@(u/np.sqrt(c))@u.T@Ri
            out[g]=A; own += R@(u*np.clip(1-s/c,0,1))@u.T@R.T
        return out, own, own
    return f
def lev(d):
    # leverage only: (I-P)^{-1/2}, 1-h floored at d
    def f(V,P,T):
        v,q = np.linalg.eigh(SYM(P)); s=np.maximum(1-v,d)
        A=(q/np.sqrt(s)[:,None,:])@np.swapaxes(q,1,2)
        return A, np.zeros_like(T), np.zeros_like(T)
    return f
FLOOR = [0.0]
ev_root = L.EventCovariance.root; po_root = L.PooledCovariance.root
def spread_floor(piece, phi):
    """The piece with its yes/no working variances floored at phi (n rows with a score -> phi/m)."""
    import dataclasses as dc
    c = piece.covariance
    if isinstance(c, L.PooledCovariance) and c.spread is not None:
        m = max(int(np.count_nonzero(np.any(c.spread>0,axis=1))),1)
        lo = np.sqrt(phi/m*(1-phi/m))
        s = np.where(c.spread>0, np.maximum(c.spread, lo), 0)
        return dc.replace(piece, covariance=dc.replace(c, spread=s))
    if isinstance(c, L.EventCovariance):
        h=c.hazards; m=max(int(np.count_nonzero(np.any(h>0,axis=(1,2)))),1)
        return dc.replace(piece, covariance=dc.replace(c, hazards=np.where(h>0,np.clip(h,phi/m,1-phi/m),0)), pull=piece.pull if piece.pull is not None else piece.pull)
    return piece
MODES = {"main":(real_roots,0), "none":(none,0)}
for d in (.25,.1,.04,.01,.0025): MODES[f"shrink{d}"]=(shrink(d),0); MODES[f"drop{d}"]=(drop(d),0); MODES[f"cap{d}"]=(capd(d),0)
MODES["lev.01"]=(lev(.01),0); MODES["lev.1"]=(lev(.1),0)
MODES["floor1"]=(real_roots,1.0); MODES["floor1cap.01"]=(capd(.01),1.0); MODES["floor1cap.04"]=(capd(.04),1.0)
OUT = []
def wrapped(pieces, jac, n, **kw):
    pieces=list(pieces); own={}; STATS.clear()
    L._unit_roots = stats
    first = real_correct(pieces, jac, n, **kw)
    L._unit_roots = real_roots
    p = first.curve.shape[1]; E=np.eye(p)
    for name,(f,phi) in ACTIVE.items():
        L._unit_roots=f
        try:
            ps=[spread_floor(x,phi) for x in pieces] if phi else pieces
            c = real_correct(ps, jac, n, **kw)
        finally: L._unit_roots=real_roots
        kk=kw.get("cluster"); se=np.sqrt(np.clip(np.diag(np.atleast_2d(L._reported(c.curve,kk,kw.get("centring"),kw.get("replicates")))),0,None))
        own[name]=dict(se=se, df=c.design.deciding_dfs(E), lost=c.design.unestimable_shares(E))
    OUT.append(dict(modes=own, stats=list(STATS)))
    return first
ACTIVE=dict(MODES)
for m in (L,I,EC):
    if hasattr(m,"correct"): m.correct=wrapped
