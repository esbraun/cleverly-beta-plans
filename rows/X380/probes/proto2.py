"""Prototype of the second X380 rule: proto2.install(cap, share). Clustered and matrix routes only; the scalar row route is unchanged.

The symmetric root of proto.py with its factor held at cap**-.5. Column j of the corrected curve is divided by sqrt(1 - s_j), with s_j the
share of its working variance that the cap took out. Withheld: over 1% in directions that a unit sets alone (as on main), or s over `share`."""
import dataclasses as dc, numpy as np
import proto
from cleverly.inference import _projection_leverage as L
CAP=.01; SHARE=.10; ALONE=L.ZERO_VARIANCE**-.5
ORIG=L._unit_roots; REAL=L.correct; WITHHELD=L.DecidingDesign.withheld
def held(V,P,T): return proto.transport(V,P,T,cap=CAP)
def alone(V,P,T):
    """The same matrices; the loss counts only directions that the unit sets alone."""
    return held(V,P,T)[0],*proto.transport(V,P,T,cap=L.ZERO_VARIANCE)[1:]
def _run(f,a,k):
    old=L._unit_roots; L._unit_roots=f
    try: return REAL(*a,**k)
    finally: L._unit_roots=old
def shares(design,a):
    form=getattr(design,"capped",None); a=np.atleast_2d(np.asarray(a,float))
    if form is None: return np.zeros(len(a))
    t=design.units.quadratic(a).sum(0); return np.einsum("mp,pq,mq->m",a,form,a)/np.where(t>0,t,1)
def correct(*a,**k):
    if L._unit_roots is not ORIG: return REAL(*a,**k)  # a test swapped the root
    one=_run(held,a,k); two=_run(alone,a,k); p=one.curve.shape[1]; design=dc.replace(two.design)
    object.__setattr__(design,"capped",one.design.lost[-1] if one.design.lost else None)
    f=1/np.sqrt(1-np.minimum(shares(design,np.eye(p)),SHARE))
    if design.variance is not None: object.__setattr__(design,"variance",design.variance*np.outer(f,f))
    return L.Corrected(one.curve*f,design)
def withheld(self,c,silent): return WITHHELD(self,c,silent)|(shares(self,c)>SHARE)
DFS=L.ReplicateForm.dfs
def init(self,columns,blocks,working):
    proto.matched(self,columns,blocks,working)
    self.target=sum(np.einsum("g,gpr,grs,gqs->pq",self.weight[u],m,v-p@v-np.swapaxes(p@v,1,2)+p@v.sum(0)@np.swapaxes(p,1,2),m,optimize=True) for u,m,v,p in blocks)
def dfs(self,c,working):
    a=np.atleast_2d(np.asarray(c,float)); out=np.zeros(len(a)); has=np.sum((a@self.whole)**2,1)>1e-10*(self.weight@working.quadratic(a))
    if has.any(): out[has]=DFS(self,a[has],working)
    free=working.quadratic(a).sum(0)<=0; out[free]=np.inf; return out
def unseen(self,c,working):
    # against the capped target: what the cap took is in the design's own record
    a=np.atleast_2d(np.asarray(c,float)); total=self.weight@working.quadratic(a)
    held=np.einsum("mp,pq,mq->m",a,self.unseen,a)+np.clip(np.einsum("mp,pq,mq->m",a,self.target,a)-np.sum((a@self.whole)**2,1),0,None)
    return np.divide(held,total,out=np.zeros_like(held),where=total>0)
def install(cap=.01,share=.10):
    global CAP,SHARE; CAP,SHARE=cap,share
    from cleverly.inference import influence as I; from cleverly import effect_curves as EC
    for m in (L,I,EC):
        if hasattr(m,"correct"): m.correct=correct
    L.DecidingDesign.withheld=withheld; L.ReplicateForm.__init__=init; L.ReplicateForm.dfs=dfs; L.ReplicateForm.unseen_shares=unseen
