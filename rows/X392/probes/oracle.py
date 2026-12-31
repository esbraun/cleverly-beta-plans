"""Differentiate the joint logistic targeting and projection equations at the population solution."""
from small import *
from scipy.special import logit
from scipy.optimize._numdiff import approx_derivative
from scipy.optimize import least_squares

def check(v,p,y,u,proj):
    X=np.c_[np.ones(6),v]
    g=np.c_[1-p,p]
    P=g[:,:,None]*np.stack([1-y,y],2)/6
    b=least_squares(lambda b:X.T@(expit(X@b)*y.sum(1)-y[:,1]),np.zeros(2),gtol=1e-14).x
    def design(b):
        e=expit(X@b)
        R,T=e[:,None]*X,(e-1)[:,None]*X
        if not proj:
            R=np.c_[np.ones(6),np.zeros(6),np.logaddexp(0,v),R]
            T=np.c_[np.zeros(6),np.ones(6),np.logaddexp(0,-v),T]
        return np.stack([R,T],1)/g[:,:,None]
    H=design(b)
    _,d,V=np.linalg.svd(H.reshape(12,-1),full_matrices=False)
    M=V.T/d
    def targ(b,h): return expit(logit(u)+(design(b)@M)@h)
    h=least_squares(lambda h:((g*(targ(b,h)-y)).ravel()@(H@M).reshape(12,-1)),np.zeros(len(d)),gtol=1e-14).x
    z=targ(b,h)
    def stack(a):
        b=a[:2]
        z=targ(b,a[2:])
        plug=X*(z.sum(1)*expit(X@b)-z[:,1])[:,None]
        return np.concatenate([np.broadcast_to(plug[:,None,None,:],(6,2,2,2)),(design(b)@M)[:,:,None,:]*(z[:,:,None,None]-np.arange(2)[:,None])],3).reshape(24,-1)
    a=np.r_[b,h]
    assert np.max(abs(P.ravel()@stack(a)))<1e-8
    L=approx_derivative(lambda a:P.ravel()@stack(a),a)
    diff=-np.linalg.solve(L,stack(a).T)[1]
    e=expit(X@b)
    D=z.sum(1)[:,None,None]+(np.arange(2)-z[:,:,None])/g[:,:,None]
    B=X.T@((e*(1-e)*z.sum(1))[:,None]*X)/6
    G=(z*np.c_[e,e-1]).sum(1)[:,None,None]+np.c_[e,e-1][:,:,None]*(np.arange(2)-z[:,:,None])/g[:,:,None]
    def curve(J): return (-np.linalg.solve(J,X.T)[1][:,None,None]*G).ravel()
    sd=lambda f:np.sqrt(np.average((f-np.average(f,weights=P.ravel()))**2,weights=P.ravel()))
    t.mode="safe"
    def get(T):
        return trial(B,np.repeat(X,4,axis=0),np.repeat(e,4),P.ravel(),np.broadcast_to(T,P.shape).ravel())
    # Even at 24 atoms check that the finite safety floor is inactive.
    A=get(D)
    O=get(y.sum(1)[:,None,None])
    assert history[-2][1]==history[-1][1]==1
    return sd(curve(B))/sd(diff),sd(curve(A))/sd(diff),sd(curve(O))/sd(diff),sd(curve(A)-diff)/sd(diff)

for proj in (False,True):
    print("projection",proj,"scope",check(s,np.full(6,.5),q,wrong,proj))
    a=np.array([check(*law,proj) for law in bank])
    print(len(a),np.quantile(a[:,0],[0,.05,.5,.95,1]),np.mean(abs(a[:,0]-1)>.05),np.max(abs(a[:,1:3]-1)),a[:,3].max())
