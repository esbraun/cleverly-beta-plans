# Prototype of the rev-2 direct learner: dense tensor dictionary (cubic B-splines of the ECDF of
# each continuous column, fully crossed with categorical cells), cell indicator as b_1, columns
# scaled to unit second moment on the training rows (no centering), CNS A.1.1 tuning with a
# FISTA inner solve, b_low = cell indicator.
import numpy as np
from scipy.interpolate import BSpline
from scipy.stats import norm
def bs(u,k):
    t=np.r_[[0]*4,np.linspace(0,1,k+2)[1:-1],[1]*4]; nb=len(t)-4
    return np.nan_to_num(np.column_stack([BSpline(t,np.eye(nb)[i],3,extrapolate=False)(np.clip(u,0,1-1e-12)) for i in range(nb)]))
def ecdf(train,x): s=np.sort(train); return np.searchsorted(s,x,side='right')/len(s)
def dense(W,ref,k,cont=(0,1),cat=2,levels=(0,1)):
    T=None
    for c in cont:
        B=bs(ecdf(ref[:,c],W[:,c]),k); T=B if T is None else np.einsum('ni,nj->nij',T,B).reshape(len(W),-1)
    return np.column_stack([np.ones(len(W))]+[T*(W[:,cat]==l)[:,None] for l in levels])
def lasso(G,M,pen,rho0,sweeps=500,tol=1e-7):
    """CNS A.2 coordinate descent: rho_k = soft(M_k - sum_{j!=k} G_kj rho_j, pen_k) / G_kk."""
    x=rho0.copy(); p=len(x); d=np.diag(G).copy(); d[d<=0]=1e-12
    for _ in range(sweeps):
        big=0.0
        for k in range(p):
            z=M[k]-G[k]@x+d[k]*x[k]; new=np.sign(z)*max(abs(z)-pen[k],0.0)/d[k]
            big=max(big,abs(new-x[k])); x[k]=new
        if big<tol*(1+np.max(np.abs(x))): break
    return x
def fit(B,Bstar,c1=1.0,c2=0.1,c3=0.1):
    """B: cell * q at the observed state; Bstar: q at the intervention state (cell = 1)."""
    s=np.sqrt(np.mean(B**2,0)); s[s==0]=1; B=B/s; Bstar=Bstar/s
    n,p=B.shape; G=B.T@B/n; M=Bstar.mean(0); rho=np.zeros(p); rho[0]=M[0]/G[0,0]
    r=c1/np.sqrt(n)*norm.ppf(1-c2/(2*p))
    for _ in range(10):
        D=np.sqrt(np.mean((B*(B@rho)[:,None]-Bstar)**2,0))+0.2; pen=r*D; pen[0]*=c3
        new=lasso(G,M,pen,rho)
        done=np.max(np.abs(new-rho))<1e-6*(1+np.max(np.abs(rho))); rho=new
        if done: break
    return rho/s
