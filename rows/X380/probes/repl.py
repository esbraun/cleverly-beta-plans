"""Does the replicate form undo a cap?  One unit holds nearly all of a direction; design JK1."""
import sys; sys.path[:0]=[__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'.']
import numpy as np, cand, trans
from cand import L, SYM
from tests.unit.test_replicate_projection_leverage import _jk1
real_init=L.ReplicateForm.__init__
def matched(self, columns, blocks, working):
    """The target is the design's expectation of the corrected units on their own."""
    self.columns=columns; self.weight=np.sum(columns**2,axis=1)
    sp=np.sqrt(np.clip(np.diag(working.total()),0,None)); sc=np.where(sp>0,sp,1.)
    b2=[b._replace(maps=b.maps/sc[:,None]) for b in blocks]
    tgt=np.zeros((len(sc),)*2)
    for u,m,v,p in b2:
        W=v-p@v-np.swapaxes(p@v,1,2)+p@v.sum(0)@np.swapaxes(p,1,2)
        tgt+=np.einsum("g,gpr,grs,gqs->pq",self.weight[u],m,W,m,optimize=True)
    self._t=tgt
    vals,vec=np.linalg.eigh(SYM(tgt)); k=vals>L._OFF_RANGE*vals[-1]
    half,white=(L._power(vals,vec,k,e) for e in (.5,-.5))
    s,t=np.linalg.eigh(SYM(white@self._expected(b2)@white)); seen=s>L._UNSEEN
    lift=L._power(s,t,seen,-.5)@white; ch=half@lift; ch[np.abs(ch)<1e-13]=0
    self.change=ch*sc[:,None]/sc; self.whole=sc[:,None]*half; gone=self.whole@(t*~seen); self.unseen=gone@gone.T
    self.blocks=tuple(b._replace(maps=lift@b.maps) for b in b2); self.s=s
rng=np.random.default_rng(1); G=40; psu=np.repeat(np.arange(G),10); n=psu.size
for eps in (0.,1e-4,1e-3,1e-2):
    x=np.where(psu==3,1.,0.)*rng.normal(1,.1,n)+np.where(psu!=3,np.sqrt(eps)*rng.normal(size=n)*1.,0)
    X=np.column_stack([np.ones(n),x]); 
    from cleverly.data.replicates import ReplicateWeights
    from tests.unit import test_replicate_projection_leverage as TT
    R=TT.replicates("JK1",psu)
    e=rng.normal(size=n)+.0; r=e-X@np.linalg.lstsq(X,e,rcond=None)[0]
    piece=L.ScorePiece(X[:,None,:],np.ones((n,1)),np.ones((n,1)),r[:,None],L.PooledCovariance(np.eye(1)),np.eye(2),rows=np.arange(n))
    J=X.T@X/n; out=[]
    for name,f in (("main",cand.real_roots),("T0",trans.transport(0)),("T.04",trans.transport(.04))):
        for ini in (real_init,matched):
            L._unit_roots=f; L.ReplicateForm.__init__=ini
            c=cand.real_correct([piece],J,n,cluster=psu,replicates=R)
            se=np.sqrt(np.diag(L.replicate_covariance(c.curve,R) if hasattr(L,"replicate_covariance") else L._reported(c.curve,psu,None,R)))
            out.append(f"{name}/{'new' if ini is matched else 'old'} se {se[1]:.3f} lost {c.design.unestimable_shares(np.eye(2))[1]:.2f} change {np.abs(c.design.form.change).max():.2f}")
    print("eps",eps," | ".join(out))
