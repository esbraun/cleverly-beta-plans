import sys,numpy as np
sys.path.append(__import__("os").path.dirname(__import__("os").path.abspath(__file__))+"/../../evidence/after-X359")
from basis import gs
from sklearn.tree import DecisionTreeRegressor
R=np.random.default_rng(356)
n=600
w=np.ones(n)
w[::13]=0
f=np.arange(n)%5
def run(order,h,qr):
    X=np.c_[np.ones(n),v+h,u,(v+h)*u][:,order]
    T=gs(X,w) if qr else np.eye(4)
    C=np.zeros_like(X)
    for a,s in [(0,-1),(1,1)]:
        g=G[:,a]
        for k in range(5):
            j=(A==a)&(f!=k)&(w>0)
            l=f==k
            z=np.unique(g[j])
            d=z[abs(g[l,None]-z).argmin(1)]
            def tree(t):
                return DecisionTreeRegressor(
                    max_depth=1,min_samples_leaf=10,random_state=0
                ).fit(g[j,None],t[j]*r[j]).predict(d[:,None])
            U=np.column_stack(
                [tree(t) for t in (X@T).T]
            )@np.linalg.inv(T)
            C[l]+=s*(A[l,None]==a)*U/g[l,None]-s*U
    b=np.linalg.solve(
        X.T@(w[:,None]*X),X.T@(w*tau)-C.T@w
    )
    e=(X*(tau+H*r-X@b)[:,None]-C)@np.linalg.inv(
        X.T@(w[:,None]*X)
    )
    j=order.index(3)
    return b[j],np.linalg.norm(w*e[:,j])
for seed in range(10):
    v,u,y=R.normal(size=(3,n))
    G=np.c_[.3+.06*np.clip(v.round(),-2,2),
            .35+.06*np.clip(u.round(),-2,2)]
    A=(R.random((n,1))>G.cumsum(1)).sum(1)
    H=(A==1)/G[:,1]-(A==0)/G[:,0]
    X=np.c_[np.ones(n),v,u,v*u]
    y=.05*y
    b=np.linalg.lstsq((w*H)[:,None]*X,w*y,rcond=None)[0]
    r=y-H*(X@b)
    tau=(1/G).sum(1)*(X@b)
    out=[]
    for order,qr in [
        ([0,3,1,2],0),([0,3,1,2],1),([0,1,2,3],1)
    ]:
        m,se=run(order,0,qr)
        out.append(abs(run(order,5,qr)[0]-m)/se)
    print(np.round(out,8))
