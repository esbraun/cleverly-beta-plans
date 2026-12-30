"""One unit holds nearly all of a direction, design JK1: does the form undo the cap or the put-back? main against the second rule."""
import sys; sys.path[:0]=['/tmp/x380','.']
import numpy as np, proto2 as P
from tests.unit import test_replicate_projection_leverage as TT
L=P.L; rng=np.random.default_rng(1); G=40; psu=np.repeat(np.arange(G),10); n=psu.size; init0=L.ReplicateForm.__init__; d0,u0=L.ReplicateForm.dfs,L.ReplicateForm.unseen_shares
for eps in (0.,1e-4,1e-3,1e-2,3e-2,1e-1):
    x=np.where(psu==3,rng.normal(1,.1,n),np.sqrt(eps)*rng.normal(size=n)); X=np.column_stack([np.ones(n),x]); R=TT.replicates("JK1",psu)
    e=rng.normal(size=n); r=e-X@np.linalg.lstsq(X,e,rcond=None)[0]; J=X.T@X/n; E=np.eye(2)
    pc=L.ScorePiece(X[:,None,:],np.ones((n,1)),np.ones((n,1)),r[:,None],L.PooledCovariance(np.eye(1)),np.eye(2),rows=np.arange(n))
    for lab in("main","new"):
        for rep in (None,R):
            if lab=="main": L.ReplicateForm.__init__,L.ReplicateForm.dfs,L.ReplicateForm.unseen_shares=init0,d0,u0; c=P.REAL([pc],J,n,cluster=psu,replicates=rep)
            else: L.ReplicateForm.__init__,L.ReplicateForm.dfs,L.ReplicateForm.unseen_shares=P.init,P.dfs,P.unseen; c=P.correct([pc],J,n,cluster=psu,replicates=rep)
            se=np.sqrt(np.diag(L._reported(c.curve,psu,None,rep))); print(f"eps {eps:<6} {lab:4} {'JK1 ' if rep is not None else 'lin.'} se {se[1]:.3f} alone {c.design.unestimable_shares(E)[1]:.3f} capped {P.shares(c.design,E)[1]:.3f} df {c.design.deciding_dfs(E)[1]:.2f}")
