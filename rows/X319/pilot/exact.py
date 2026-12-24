"""Exact checks of the correction: unbiased, equivariant, equal to X231's root at equal weights."""
import numpy as np, proto2 as proto
from cleverly.inference.cluster import deciding_clusters_df
rng=np.random.default_rng(7)
def Amat(U,D,S,code,G):
    # A_g by applying correct() to unit residuals: recover the linear map residual -> corrected cluster score
    n,R,q=U.shape; out=np.zeros((G,q,n*R))
    for i in range(n):
        for r in range(R):
            e=np.zeros((n,R)); e[i,r]=1; out[:,:,i*R+r]=proto.correct(U,D,e,S,code,G)[1]
    return out
def fitted(U,D):  # residual maker: r_hat = r - D B^-1 U' r
    n,R,q=U.shape; X=D.reshape(-1,q); Z=U.reshape(-1,q); return np.eye(n*R)-X@np.linalg.solve(Z.T@X,Z.T)
for name,cl,wt,vv,R in [("rows",0,0,0,1),("rows, weights",0,1,0,1),("rows, weights, v",0,1,1,1),("clusters",1,0,0,1),("clusters, weights, v",1,1,1,1),("clusters, 2 arms",1,1,0,2)]:
    n=60; q=3; code=np.repeat(np.arange(15),4) if cl else np.arange(n); G=code.max()+1
    V=np.zeros(n); V[[1,5,9,17,30,31]]=1; X=np.stack([np.ones(n),V,rng.normal(size=n)],1)
    H=np.stack([X*rng.uniform(.5,2,n)[:,None] for _ in range(R)],1); w=np.exp(.7*rng.normal(size=n)) if wt else np.ones(n); v=rng.uniform(.6,1.4,n) if vv else np.ones(n)
    U=w[:,None,None]*H; D=v[:,None,None]*H; S=np.array([[1.,.4],[.4,.8]])[:R,:R]; M=fitted(U,D)
    Sig=np.kron(np.eye(n),S); L=Amat(U,D,S,code,G)@M
    truth=np.einsum("nrp,rs,nsq->pq",U,S,U); est=np.einsum("gpa,ab,gqb->pq",L,Sig,L)
    raw=np.zeros((G,q,n*R)); 
    for i in range(n):
        for r in range(R): raw[code[i],:,i*R+r]=U[i,r]
    pl=np.einsum("gpa,ab,gqb->pq",raw@M,Sig,raw@M)
    T=np.array([[1,0,0],[.7,2,0],[-.3,.2,1.5]]); e=rng.normal(size=(n,R)); a=proto.correct(U,D,e,S,code,G)[1]@T.T; b=proto.correct(U@T.T,D@T.T,e,S,code,G)[1]
    c=np.linalg.solve(np.einsum("nrp,nrq->pq",U,D),np.eye(q))[1]
    g=np.array([c@np.einsum("nrp,rs,nsq->pq",U[code==k],S,U[code==k])@c for k in range(G)])
    Q=np.einsum("p,gpa->ga",c,L)@np.linalg.cholesky(Sig); K=Q@Q.T; dx=np.trace(K)**2/np.sum(K*K)
    alt=proto.correct(U,D,e,S,code,G); 
    print(f"{name:22s} E/truth plain {(c@pl@c)/(c@truth@c):.4f} corrected-truth {np.abs(est-truth).max()/np.abs(truth).max():.1e} recode {np.abs(a-b).max():.1e} vs (I-L)^-1/2 {np.abs(alt[1]-alt[3]).max():.1e} df closed {deciding_clusters_df(g):.2f} matrix {dx:.2f}")
# binary: row variance v_i, D = v H, no weights: V_g = L_g V, so the root (I - L_g)^(-1/2) is the rule
n=60; X=np.stack([np.ones(n),rng.integers(0,2,n),rng.normal(size=n)],1); v=rng.uniform(.05,.25,n); U=X[:,None,:]; D=v[:,None,None]*U; e=rng.normal(size=(n,1)); a=proto.correct(U,D,e,v[:,None,None],np.arange(n),n); print("binary row variance vs root %.1e"%np.abs(a[1]-a[3]).max())
# a lone level: its unit's corrected score is zero in every coding
for cl in (0,1):
    kept=0
    for s in range(200):
        r=np.random.default_rng(s); lone=np.zeros(n); lone[:4 if cl else 1]=1; Q=np.linalg.qr(r.normal(size=(3,3)))[0]; X=np.stack([np.ones(n),r.normal(size=n),lone],1)@Q; w=np.exp(.5*r.normal(size=n))
        U=(w[:,None]*X)[:,None,:]; D=X[:,None,:]; e=r.normal(size=(n,1)); e=e-D[:,0]@np.linalg.solve(np.einsum("nrp,nrq->pq",U,D),np.einsum("nrp,nr->p",U,e))[:,None]
        code=np.repeat(np.arange(15),4) if cl else np.arange(n); t=proto.correct(U,D,e,np.eye(1),code,code.max()+1); kept+=abs((t[1]@Q.T)[0,2])>1e-6*np.abs(t[1]).max()
    print("clusters" if cl else "rows","lone level kept in",kept,"of 200")
