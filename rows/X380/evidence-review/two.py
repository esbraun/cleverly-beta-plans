"""A correct Gaussian working law, OLS on two disjoint groups of rows. Group A: one row with leverage pA (deciding).
Group B: one row with leverage pB. Independent N(0,1) errors, known truth 0. Does the shared weight cost B coverage?"""
import numpy as np,sys
from scipy.stats import t as T
from guard import L,REAL,stats,apply,cov
rng=np.random.default_rng(3801)
def col(p,m): # one row with share p of sum x^2, others equal
    return np.r_[np.sqrt(p/(1-p)*(m-1)),np.ones(m-1)]
def run(pA,pB,m=10,N=4000):
    n=2*m; X=np.zeros((n,2)); X[:m,0]=col(pA,m); X[m:,1]=col(pB,m); J=X.T@X/n; H=np.linalg.solve(X.T@X,X.T); R=np.eye(n)-X@H
    out=[]
    for _ in range(N):
        e=rng.normal(size=n); s2=1.
        pc=L.ScorePiece(X[:,None,:],np.ones((n,1)),np.ones((n,1)),(R@e)[:,None],L.PooledCovariance(np.eye(1)),np.eye(2))
        raw=L.first_order_curve([pc],J,n); c=REAL([pc],J,n); b,f,t,a=stats(c,raw,{})
        out.append([a,*np.abs(H@e),*np.sqrt(np.diag(b)),*np.sqrt(np.diag(cov(apply(c,raw,{},a).curve,{}))),*np.sqrt(np.diag(cov(apply(c,raw,{},a**.5).curve,{})))])
    o=np.array(out); df=c.design.deciding_dfs(np.eye(2)); q=T.ppf(.975,df)
    cv=[(o[:,1:3]<=q*o[:,k:k+2]).mean(0).round(4) for k in (3,5,7)]
    print(f"pA {pA} pB {pB} df {df.round(2)} active {(o[:,0]<1).mean():.3f} main {cv[0]} guard {cv[1]} sqrt-weight {cv[2]}",flush=True)
for a,b in [(.95,.1),(.95,.5),(.95,.7),(.99,.7),(.8,.7),(.7,.7),(.5,.5),(.6,.6),(.75,.1),(.85,.1)]: run(a,b)
