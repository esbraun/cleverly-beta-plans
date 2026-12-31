"""X356 prototype, not library code: DRTMLE's projection in a basis built from the design alone, coefficients mapped back.
BASIS: raw; mix (the basis times B: a recoding that nothing else in the fit can see); canon (weighted orthonormal: the constant first when the span holds it, then the generalised principal axes of the 4th moment, sign by skewness; equal axes and zero skewness are settled by the user's terms in their declared order).
DIGITS rounds the canonical columns, so that the rounding of a coding cannot reach a learner. JITTER perturbs them by that relative size."""
import numpy as np
from dataclasses import replace
import cleverly.effect_modification as EM
CFG=dict(BASIS="canon",DIGITS=None,JITTER=0.);LAST={};_ev=EM.EffectModificationSet.evaluate.__func__
def canon(phi,w):
    """T with phi T orthonormal under w. Depends on the span of phi only."""
    w=w/w.mean();n,p=phi.shape;s=np.sqrt((w[:,None]*phi**2).mean(0));X=phi/s
    r=np.linalg.qr(np.sqrt(w/n)[:,None]*X,mode='r');U=np.linalg.solve(r.T,X.T).T
    r2=np.linalg.qr(np.sqrt(w/n)[:,None]*U,mode='r');U=np.linalg.solve(r2.T,U.T).T;r=r2@r    # twice, so an ill-conditioned coding stays orthonormal; a row of weight zero takes no part; orthonormal in the span
    c=(w[:,None]*U).mean(0)                                                       # projection of 1 on the span
    if abs(c@c-1)<1e-10:                                                          # the constant is in the span
        Q,_=np.linalg.qr(np.column_stack([c,np.eye(p)]));Q=Q[:,:p];Q[:,0]=c
        rest=Q[:,1:]
        lead=[c]
    else: rest=np.eye(p);lead=[]
    Z=U@rest
    if Z.shape[1]:
        m=(w[:,None]*Z).T@(Z*(Z**2).sum(1)[:,None])/n                              # rotates with Z, eigenvectors are functions of the span
        P=(w[:,None]*Z).T@X/n;P=P/np.maximum(np.linalg.norm(P,axis=0),1e-8)        # the terms, seen in Z
        ev,V=np.linalg.eigh(m);k=0;cols=[]
        while k<len(ev):                                                          # a block of equal eigenvalues has no axes of its own
            e=k+1
            while e<len(ev) and ev[e]-ev[e-1]<=1e-5*max(abs(ev[-1]),1e-300): e+=1
            A=Z@V[:,k:e];sk=(w*A[:,0]**3).mean()
            if e-k==1 and abs(sk)>1e-8: cols.append(V[:,k:e]*np.sign(sk))
            else:                                                                 # the terms that span it, in their declared order
                O=np.zeros((e-k,0))
                for c in (V[:,k:e].T@P).T:
                    d=c-O@(O.T@c)
                    if np.linalg.norm(d)>1e-6: d=d/np.linalg.norm(d);d=d-O@(O.T@d);O=np.column_stack([O,d/np.linalg.norm(d)])
                    if O.shape[1]==e-k: break
                cols.append(V[:,k:e]@O)
            k=e
        rest=rest@np.column_stack(cols)
    R=np.column_stack(lead+[rest]) if lead else rest
    return np.diag(1/s)@np.linalg.solve(r,R)
def evaluate(cls,spec,data):
    e=_ev(cls,spec,data)
    if CFG["BASIS"]=="raw": LAST["T"]=np.eye(e.design.shape[1]);return e
    if CFG["BASIS"]=="mix": LAST["T"]=np.asarray(CFG["B"],float);return replace(e,design=np.asarray(e.design,float)@LAST["T"])
    phi=np.asarray(e.design,float)@np.asarray(CFG.get("B",np.eye(e.design.shape[1])),float);T=canon(phi,np.asarray(data.weights,float));D=phi@T
    if CFG["JITTER"]: D=D*(1+CFG["JITTER"]*np.random.default_rng(CFG.get("SEED",1)).normal(size=D.shape))
    if CFG["DIGITS"]: D=np.round(D,CFG["DIGITS"])
    LAST["T"]=np.asarray(CFG.get("B",np.eye(len(T))),float)@T;return replace(e,design=D)
EM.EffectModificationSet.evaluate=classmethod(evaluate)
