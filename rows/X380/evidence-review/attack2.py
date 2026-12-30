"""Inputs the plan does not name. OLS pieces, truth 0, homoskedastic normal errors unless said. Coverage of shown (df>=2) coefficients."""
import numpy as np
from scipy.stats import t as T
from guard import L,REAL,stats,apply,cov
def go(tag,X,cl,err,N=1500,spread=None,contrast=None,scale=None,w=None,seed=5):
    rng=np.random.default_rng(seed); n,p=X.shape; w=np.ones(n) if w is None else w; WX=X*w[:,None]; J=X.T@WX/n; H=np.linalg.solve(X.T@WX,WX.T); R=np.eye(n)-X@H; C=np.eye(p) if contrast is None else np.vstack([np.eye(p),contrast]); o=[]
    for _ in range(N):
        e=err(rng); pc=L.ScorePiece(X[:,None,:],w[:,None],w[:,None],(R@e)[:,None],L.PooledCovariance(np.eye(1)*1.0,spread),np.eye(p))
        k={} if cl is None else {"cluster":cl}
        m=REAL([pc],J,n,**k); raw=L.first_order_curve([pc],J,n); b,f,t,a=stats(m,raw,k); g=cov(apply(m,raw,k,a).curve,k); s=lambda c:np.sqrt(np.einsum("ij,jk,ik->i",C,c,C))
        o.append(np.r_[a,np.abs(C@(H@e)),s(b),s(f),s(g)])
    o=np.array(o); q=len(C); df=m.design.deciding_dfs(C); z=T.ppf(.975,np.maximum(df,1)); se=o[:,1+q:].reshape(N,3,q); e=o[:,1:1+q]
    c=[(e<=z*se[:,k]).mean(0) for k in (0,1,2)]; sh=df>=2
    print(tag,"df",df.round(1),"active",(o[:,0]<1).mean().round(3),"| shown: main",c[0][sh].round(3),"guard",c[2][sh].round(3),"| max SE/median main",(se[:,0]/np.median(se[:,0],0)).max(0)[sh].round(1),"guard",(se[:,2]/np.median(se[:,0],0)).max(0)[sh].round(1),flush=True)
r=np.random.default_rng(1)
# 1 crossed design, clusters, cluster random effect, unequal sizes, contrast of two affected coefficients
sz=np.array([60,20,10,8,6,5,4,4]); cl=np.repeat(np.arange(8),sz); n=len(cl); a=(r.random(8)<.4).astype(float)[cl]; x=r.normal(size=n)
X=np.c_[np.ones(n),x,(cl==0)*1.+.05*r.normal(size=n),x*(cl<2)]
go("clusters, effect",X,cl,lambda g:g.normal(size=n)+.5*g.normal(size=8)[cl],contrast=np.array([[1,0,1,0],[0,1,0,1.]]))
# 2 zero weights for half the rows of three clusters
w=np.where((cl%3==0)&(r.random(n)<.5),0.,1.)
go("zero weights",X,cl,lambda g:g.normal(size=n),w=w,contrast=np.array([[1,0,1,0.]]))
# 3 one-value cluster: errors zero everywhere but one cluster
go("one-value outcome outside one cluster",X,cl,lambda g:g.normal(size=n)*(cl==1))
go("constant outcome",X,cl,lambda g:np.zeros(n))
# 4 changed units, 1e-6 to 1e6 per column
go("units changed",X*np.array([1e-6,1e3,1e6,1.]),cl,lambda g:g.normal(size=n)+.5*g.normal(size=8)[cl])
# 5 understated working variance (rows with fitted p near 0), rare jumps of size one
s=np.where(cl<6,1.,1e-4)[:,None]
go("working variance 1e-8 in two clusters",X,cl,lambda g:g.normal(size=n)*np.where(cl<6,1.,1e-4)+(g.random(8)<.02)[cl]*(cl>=6),spread=s)
# 6 many clusters, ordinary: should never act
cc=np.repeat(np.arange(200),5); Z=np.c_[np.ones(1000),r.normal(size=1000),r.random(1000)<.02]
go("200 clusters, 2% group",Z,cc,lambda g:g.normal(size=1000)+.5*g.normal(size=200)[cc],N=400)
