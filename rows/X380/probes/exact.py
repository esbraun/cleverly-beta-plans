"""Enumerate a working law. Look for collateral changes in an orthogonal contrast."""
from itertools import product
import numpy as np
from guard import L,REAL,stats,apply,cov

def run(n=8):
    X=np.zeros((n,2))
    X[:4,0]=[15.,1.,1.,1.]
    X[4:,1]=1.
    J=X.T@X/n
    r=np.eye(n)-X@np.linalg.solve(X.T@X,X.T)
    # Independent errors of variance one. The first direction is not reportable.
    # The second is estimable and its scores do not see the first four rows.
    out=[]
    for e in product([-1.,1.],repeat=n):
        pc=L.ScorePiece(X[:,None,:],np.ones((n,1)),np.ones((n,1)),(r@e)[:,None],
                        L.PooledCovariance(np.eye(1)),np.eye(2))
        raw=L.first_order_curve([pc],J,n)
        c=REAL([pc],J,n)
        b,f,t,a=stats(c,raw,{})
        y=apply(c,raw,{},a).curve
        out.append((a,*np.diag(c.curve.T@c.curve/n**2),*np.diag(y.T@y/n**2),
                    b[1,1],cov(y,{})[1,1]))
    vals=np.array(out)
    print("n",n,"df",c.design.deciding_dfs(np.eye(2)),"truth",np.diag(t),"active",
          (vals[:,0]<1).sum(),"min a",min(vals[:,0]),"means",vals.mean(0))

if __name__=="__main__": run()
