# Prototype cost of one direct point-mean representer fit: CNS A.1.1 tuning with a FISTA inner
# solve, c1 CV on 5 inner folds of each of 10 outer training folds, dense tensor dictionary.
import numpy as np, time
from scipy.interpolate import BSpline
from scipy.stats import norm
def bs(u,k):
    t=np.r_[[0]*4,np.linspace(0,1,k+2)[1:-1],[1]*4]; nb=len(t)-4
    return np.nan_to_num(np.column_stack([BSpline(t,np.eye(nb)[i],3,extrapolate=False)(np.clip(u,0,1-1e-12)) for i in range(nb)]))
def ecdf(train,x): s=np.sort(train); return np.searchsorted(s,x,side='right')/len(s)
def dictionary(W,ref,k):
    u1=ecdf(ref[:,0],W[:,0]);u2=ecdf(ref[:,1],W[:,1])
    T=np.einsum('ni,nj->nij',bs(u1,k),bs(u2,k)).reshape(len(W),-1)
    return np.column_stack([T*(W[:,2]==0)[:,None],T*(W[:,2]==1)[:,None]])
def lasso(G,M,r,D,rho0,iters=2000,tol=1e-9):
    L=2*np.linalg.eigvalsh(G)[-1]+1e-12; x=rho0.copy(); y=x.copy(); t=1
    for _ in range(iters):
        grad=2*(G@y-M); z=y-grad/L; thr=2*r*D/L
        xn=np.sign(z)*np.maximum(np.abs(z)-thr,0); tn=(1+np.sqrt(1+4*t*t))/2
        y=xn+(t-1)/tn*(xn-x)
        if np.max(np.abs(xn-x))<tol: x=xn;break
        x=xn;t=tn
    return x
def tune(B,Bstar,c1,c2=0.1,c3=0.1):
    n,p=B.shape; G=B.T@B/n; M=Bstar.mean(0)
    low=[0]; rho=np.zeros(p)
    rho[low]=np.linalg.solve(G[np.ix_(low,low)]+1e-10,M[low])
    r=c1/np.sqrt(n)*norm.ppf(1-c2/(2*p))
    for _ in range(10):
        Dh=np.sqrt(np.mean((B*(B@rho)[:,None]-Bstar)**2,0))+0.2; Dh[0]*=c3
        new=lasso(G,M,r,Dh,rho)
        if np.max(np.abs(new-rho))<1e-6: rho=new;break
        rho=new
    return rho
rng=np.random.default_rng(1)
for n in (500,1000):
    W=np.column_stack([rng.uniform(-1,1,n),rng.uniform(-1,1,n),rng.binomial(1,.5,n)])
    g=1/(1+np.exp(-(0.2+0.5*W[:,0]-0.4*W[:,1]+1.6*W[:,0]*W[:,1]*(2*W[:,2]-1)))); A=rng.binomial(1,g)
    folds=rng.permutation(n)%10; t0=time.time(); k=max(1,int((0.9*n)**0.2))
    for v in range(10):
        tr=np.where(folds!=v)[0]; ref=W[tr]
        inner=rng.permutation(len(tr))%5
        for c1 in (1.25,1,0.75,0.5):
            for u in range(5):
                itr=tr[inner!=u]; Bs=dictionary(W[itr],ref,k); B=Bs*(A[itr]==1)[:,None]
                tune(B,Bs,c1)
        Bs=dictionary(W[tr],ref,k); tune(Bs*(A[tr]==1)[:,None],Bs,1.0)
    print(n,"k",k,"p",Bs.shape[1],"seconds per arm",round(time.time()-t0,2))
