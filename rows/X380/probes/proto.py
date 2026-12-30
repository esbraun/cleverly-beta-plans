"""Prototype of the X380 rule, installed over the library: import proto; proto.install(cap)."""
import numpy as np
from cleverly.inference import _projection_leverage as L
SYM=L._symmetric; CAP=.04; FLOOR=1e-8
REAL=L._unit_roots; REAL_INIT=L.ReplicateForm.__init__
def root(M):
    v,q=np.linalg.eigh(SYM(M)); return (q*np.sqrt(np.clip(v,0,None))[...,None,:])@np.swapaxes(q,-1,-2)
def fitted(V,P,T):
    c=P@V; return SYM(V-c-np.swapaxes(c,1,2)+P@T@np.swapaxes(P,1,2))
def transport(V,P,T,cap=None,floor=None):
    """The symmetric A with A W A = V, in the basis where the pull is the identity.

    A direction where the unit holds under `floor` of the average variance keeps its score."""
    cap=CAP if cap is None else cap; floor=FLOOR if floor is None else floor
    r=T.shape[0]; I=np.eye(r); zero=np.zeros_like(T)
    v,q=np.linalg.eigh(V); keep=v>floor*np.trace(T)/r
    R=q*np.sqrt(np.where(keep,v,0.))[:,None,:]
    m,u=np.linalg.eigh(SYM(np.swapaxes(R,1,2)@fitted(V,P,T)@R)+(~keep)[:,:,None]*I)
    # a unit that sets a direction alone has m = 0 there up to rounding; the cap then holds it
    m=np.maximum(m,1e-30+1e-15*m[:,-1:]*0+1e-20*np.max(v,axis=1,initial=0.)[:,None]**2)
    Q=R@u; A=SYM((Q/np.sqrt(m)[:,None,:])@np.swapaxes(Q,1,2)+(q*(~keep)[:,None,:])@np.swapaxes(q,1,2))
    own,taken=zero.copy(),zero.copy()
    if cap:
        t,q=np.linalg.eigh(A); top=cap**-.5
        for g in np.flatnonzero(t[:,-1]>top):
            c=np.minimum(t[g],top); A[g]=(q[g]*c)@q[g].T; S=(q[g]*(c/t[g]))@q[g].T
            own+=(I-S)@V[g]@(I-S); taken+=V[g]-S@V[g]@S
    return A,SYM(own),SYM(taken)
def matched(self, columns, blocks, working):
    self.columns=columns; self.weight=np.asarray(np.sum(columns**2,axis=1),float)
    sp=np.sqrt(np.clip(np.diag(working.total()),0,None)); sc=np.where(sp>0,sp,1.)
    b2=[b._replace(maps=b.maps/sc[:,None]) for b in blocks]; tgt=np.zeros((len(sc),)*2)
    for u,m,v,p in b2:
        W=v-p@v-np.swapaxes(p@v,1,2)+p@v.sum(0)@np.swapaxes(p,1,2)
        tgt+=np.einsum("g,gpr,grs,gqs->pq",self.weight[u],m,W,m,optimize=True)
    vals,vec=np.linalg.eigh(SYM(tgt)); k=vals>L._OFF_RANGE*max(vals[-1],0)
    half,white=(L._power(vals,vec,k,e) for e in (.5,-.5))
    s,t=np.linalg.eigh(SYM(white@self._expected(b2)@white)); seen=s>L._UNSEEN
    lift=L._power(s,t,seen,-.5)@white; ch=half@lift; ch[np.abs(ch)<1e-13]=0
    self.change=ch*sc[:,None]/sc; self.whole=sc[:,None]*half; gone=self.whole@(t*~seen); self.unseen=gone@gone.T
    self.blocks=tuple(b._replace(maps=lift@b.maps) for b in b2)
def install(cap=.04):
    global CAP; CAP=cap; L._unit_roots=transport; L.ReplicateForm.__init__=matched
