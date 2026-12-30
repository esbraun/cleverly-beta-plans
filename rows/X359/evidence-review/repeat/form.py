import numpy as np
from scipy.special import expit,logit
def near(z,x):
    z=np.unique(z)
    j=np.searchsorted(z,x)
    a,b=z[np.maximum(0,j-1)],z[np.minimum(len(z)-1,j)]
    return np.where(x-a<=b-x,a,b)
def fit(x,a,y,g,q,w,fold=None,degree=1,nearest=True,solve=True):
    n=len(a); w=w/w.mean(); W=w[:,None]; inv=np.linalg.inv(x.T@(W*x)/n)
    h=((a==1)/g[:,1]-(a==0)/g[:,0])[:,None]*x
    if solve:
        off=logit(q); e=np.zeros(x.shape[1])
        for _ in range(40):
            p=expit(off[np.arange(n),a]+h@e)
            score=h.T@(w*(y-p))
            if max(abs(score))<1e-9: break
            e+=np.linalg.solve(h.T@((w*p*(1-p))[:,None]*h),score)
        q=expit(off+np.c_[-1/g[:,0],1/g[:,1],np.zeros((n,g.shape[1]-2))]*(x@e)[:,None])
    mu=q[:,1]-q[:,0]; b=inv@x.T@(w*mu)/n
    d=x*mu[:,None]+h*(y-q[np.arange(n),a])[:,None]
    c=np.zeros_like(d)
    for k,s in enumerate((-1,1)):
        z=g[:,k]
        for j in ([0] if fold is None else np.unique(fold)):
            test=np.ones(n,bool) if fold is None else fold==j
            t=(a==k)&(w>0)
            if fold is not None:t &= ~test
            u=near(z[t],z[test]) if nearest else z[test]
            V=lambda v:np.vander(v,degree+1)
            weights=np.sqrt(W[t])
            coef=np.linalg.lstsq(weights*V(z[t]),weights*x[t]*(y[t]-q[t,k])[:,None],rcond=None)[0]
            c[test]+=s*((a[test]==k)/z[test]-1)[:,None]*(V(u)@coef)
    r=b-inv@(W*c).mean(0)
    curve=lambda b,c:W*(d-x*(x@b)[:,None]-c)@inv
    return b,r,curve(b,0),curve(r,c),c,q
