# Population projections of alpha0 onto the rev-1 additive sieve and the rev-2 dense tensor sieve,
# and the limit ATE bias of a main-terms logistic Q paired with each (reviewer span.py/bias.py method).
import numpy as np
from scipy.interpolate import BSpline
from numpy.polynomial.legendre import leggauss
from scipy.optimize import minimize
ex=lambda z:1/(1+np.exp(-z))
def bs(u,k,drop=True):
    t=np.r_[[0]*4,np.linspace(0,1,k+2)[1:-1],[1]*4]; nb=len(t)-4
    B=np.column_stack([BSpline(t,np.eye(nb)[i],3,extrapolate=False)(u) for i in range(nb)])
    B=np.nan_to_num(B); return B[:,1:] if drop else B
x,wq=leggauss(64); a,b=np.meshgrid(x,x,indexing='ij')
W1=np.tile(a.ravel(),2);W2=np.tile(b.ravel(),2);W3=np.repeat([0.,1.],a.size);pw=np.tile(np.outer(wq,wq).ravel()/4,2)*0.5
u1=(W1+1)/2;u2=(W2+1)/2
LAWS={
 "PL":(lambda: 0.3+0.9*W1-0.7*W2+0.8*W1*W2+0.3*W3, lambda A:-0.4+0.8*A+0.7*W1+0.9*W2**2-0.7*A*W2+0.4*W3),
 "DL":(lambda: 0.3+0.9*W1-0.7*W2+0.8*W1*W2+0.3*W3+0.6*np.sin(np.pi*W1), lambda A:-0.4+0.8*A+0.7*W1+0.9*W2**2-0.7*A*W2+0.4*W3+0.6*W1*W2),
 "NA":(lambda: 0.2+0.5*W1-0.4*W2+1.6*W1*W2*(2*W3-1), lambda A:-0.3+0.7*A+0.5*W1+0.4*W2+1.4*W1*W2*(2*W3-1)-0.8*A*W1*W2*(2*W3-1)),
}
def additive(k):
    main=np.column_stack([u1,u2,W3])
    return np.column_stack([np.ones_like(u1),main,bs(u1,k),bs(u2,k),u1*u2,u1*W3,u2*W3])
def dense(k):
    B1=bs(u1,k,False);B2=bs(u2,k,False)
    T=np.einsum('ni,nj->nij',B1,B2).reshape(len(u1),-1)
    return np.column_stack([T*(W3==0)[:,None],T*(W3==1)[:,None]])
def proj(q,y,w):
    c,*_=np.linalg.lstsq(q*np.sqrt(w)[:,None],y*np.sqrt(w),rcond=None); return q@c
for law,(lg,lq) in LAWS.items():
    g1=ex(lg()); Q=lambda A: ex(lq(A))
    Q1,Q0=Q(1),Q(0);ate=np.sum(pw*(Q1-Q0))
    V=np.sum(pw*((Q1-Q0-ate)**2+Q1*(1-Q1)/g1+Q0*(1-Q0)/(1-g1)))
    X=lambda A: np.column_stack([np.ones_like(W1),np.full_like(W1,A),W1,W2,W3])
    def nll(beta):
        s=0
        for A,pa in ((1,g1),(0,1-g1)):
            p=ex(X(A)@beta);y=Q(A); s-=np.sum(pw*pa*(y*np.log(p)+(1-y)*np.log(1-p)))
        return s
    beta=minimize(nll,np.zeros(5),method='BFGS').x
    print(f"{law}: ATE={ate:.4f} V={V:.3f} g in [{g1.min():.3f},{g1.max():.3f}]")
    for name,mk,ks in (("additive",additive,(2,8,16)),("dense",dense,(0,1,2,3,5,8)),("mainterms",lambda k:np.column_stack([np.ones_like(u1),u1,u2,W3]),(0,))):
        for k in ks:
            q=mk(k); out=[]; bias=0; armb={}
            for A,pa in ((1,g1),(0,1-g1)):
                w=pw*pa; abar=proj(q,1/pa,w); err=np.sqrt(np.sum(w*(abar-1/pa)**2)); rel=err/np.sqrt(np.sum(w*(1/pa)**2))
                Qb=ex(X(A)@beta); ba=np.sum(w*(abar-1/pa)*(Q(A)-Qb)); armb[A]=ba; bias+= ba if A==1 else -ba; out.append(rel)
            sd=np.sqrt(V/4000)
            # arm-mean variance for standardized arm bias
            V1=np.sum(pw*((Q1-np.sum(pw*Q1))**2+Q1*(1-Q1)/g1)); V0=np.sum(pw*((Q0-np.sum(pw*Q0))**2+Q0*(1-Q0)/(1-g1)))
            print(f"  {name:9s} k={k:2d} p/arm={q.shape[1]:3d} rel err a1={out[0]:.4f} a0={out[1]:.4f} | Qwrong limit bias: ate/SD@4000={bias/sd:+.3f} ey1/SD={armb[1]/np.sqrt(V1/4000):+.3f} ey0/SD={-armb[0]/np.sqrt(V0/4000):+.3f}")
