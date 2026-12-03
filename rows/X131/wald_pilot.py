import numpy as np, sys
from scipy import stats
B=10
edges=np.linspace(0,1,B+1)
def contrib(lo,hi):
    # uniform on [lo,hi]; point mass if hi==lo
    n=lo.size; c=np.zeros((n,B))
    w=hi-lo; pt=w<=1e-14
    for k in range(B):
        a,b=edges[k],edges[k+1]
        ov=np.clip(np.minimum(hi,b)-np.maximum(lo,a),0,None)
        c[:,k]=np.where(pt,0.0,ov/np.where(pt,1,w))
    idx=np.minimum((lo*B).astype(int),B-1)
    c[np.arange(n)[pt],idx[pt]]=1.0
    return c
def wald(c):
    n=c.shape[0]; d=c.mean(0)[:-1]-1/B
    z=c[:,:-1]-1/B
    S=z.T@z/n
    w,V=np.linalg.eigh(S); keep=w>1e-10*w.max()
    q=V[:,keep].T@d
    W=n*np.sum(q**2/w[keep]); return stats.chi2.sf(W,keep.sum())
def fit_exp(x,t,d):
    X=np.column_stack([np.ones_like(x),x]); b=np.zeros(2)
    for _ in range(30):
        mu=np.exp(X@b)*t; g=X.T@(d-mu); H=(X*mu[:,None]).T@X
        b=b+np.linalg.solve(H,g)
    return b
def run(n,r,mode,rng):
    x=rng.normal(size=n); T=rng.exponential(1/np.exp(0.5*x)); C=rng.exponential(1/(r*np.exp(0.5*x)))
    t=np.minimum(T,C); d=(T<=C).astype(float)
    if mode=='true': lam=np.exp(0.5*x)
    else:
        lam=np.empty(n)
        if mode=='insample': b=fit_exp(x,t,d); lam=np.exp(b[0]+b[1]*x)
        else:
            f=rng.permutation(np.arange(n)%10)
            for k in range(10):
                tr=f!=k; b=fit_exp(x[tr],t[tr],d[tr]); lam[~tr]=np.exp(b[0]+b[1]*x[~tr])
    S=np.exp(-lam*t)
    lo=np.where(d==1,S,0.0); hi=S
    return wald(contrib(lo,hi))
rng=np.random.default_rng(1)
R=int(sys.argv[1])
for n in (500,1000,2000):
  for r in (0.0001,0.5,2.0):
    out=[]
    for mode in ('true','cf','insample'):
        p=np.array([run(n,r,mode,rng) for _ in range(R)]); out.append(f"{mode}={np.mean(p<0.05):.3f}")
    print(n,r,*out,flush=True)
