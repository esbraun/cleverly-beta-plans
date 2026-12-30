import sys,os; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),'.']
import numpy as np, proto, cand; from cand import L
from tests.unit import test_replicate_projection_leverage as TT
psu=np.repeat(np.arange(40),10); n=psu.size
for lone in ("cluster","one row"):
    x=(psu==3)*1. if lone=="cluster" else (np.arange(n)==5)*1.
    rng=np.random.default_rng(0); X=np.column_stack([np.ones(n),x]); e=rng.normal(size=n); r=e-X@np.linalg.lstsq(X,e,rcond=None)[0]
    pc=L.ScorePiece(X[:,None,:],np.ones((n,1)),np.ones((n,1)),r[:,None],L.PooledCovariance(np.eye(1)),np.eye(2),rows=np.arange(n))
    for nm,(f,i) in {"main":(cand.real_roots,proto.REAL_INIT),"new":(proto.transport,proto.matched)}.items():
        L._unit_roots=f; L.ReplicateForm.__init__=i; c=cand.real_correct([pc],X.T@X/n,n,cluster=psu,replicates=TT.replicates("JK1",psu)).design
        A=np.array([[1.,0],[0,1],[1,1]]); print(lone,nm,"df",c.deciding_dfs(A),"lost",c.unestimable_shares(A))
