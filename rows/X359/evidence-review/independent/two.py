import numpy as np
from scipy.special import expit,logit
r=np.random.default_rng(7359)
def run(n):
    v,w=r.normal(size=(2,n))
    X=np.c_[np.ones(n),v,w]
    g=expit(.6*v-.4*w)
    a=(r.random(n)<g).astype(float)
    truth=v+w+1.5*v*w
    m=np.c_[truth,truth+1+v+.5*w]
    y=m[np.arange(n),a.astype(int)]+r.normal(size=n)
    span=1.2*np.ptp(y)
    lo=y.min()-span/12
    b=np.linalg.lstsq(np.c_[X,a],y,rcond=None)[0]
    Q=(X@b[:3])[:,None]+b[3]*np.arange(2)
    y=(y-lo)/span
    h=np.c_[-1/(1-g),1/g]
    H=X*np.where(a,h[:,1],h[:,0])[:,None]
    M=np.linalg.inv(X.T@X)
    B=np.vander(g,4)
    def fit(initial,oracle=False):
        off=logit(np.clip((initial-lo)/span,1e-6,1-1e-6))
        C=np.zeros_like(X)
        e=np.zeros(3)
        for step in range(2):
            for j in range(12):
                q=expit(off+h*(X@e)[:,None])
                p=np.where(a,q[:,1],q[:,0])
                S=H.T@(y-p)-C.sum(0)
                if abs(S).max()<1e-9: break
                e+=np.linalg.solve(H.T@(H*(p*(1-p))[:,None]),S)
            t=q[:,1]-q[:,0]
            beta=M@X.T@t
            D=(X*(t-X@beta)[:,None]+H*(y-p)[:,None]-C)@M*span
            yield beta*span,np.linalg.norm(D,axis=0)
            if step: break
            R=X*(y-p)[:,None]
            for u in (0,1):
                mask=a==u
                target=X*((m[:,u]-lo)/span-q[:,u])[:,None] if oracle else R
                C+=((a-g)/(g if u else 1-g))[:,None]*(B@np.linalg.lstsq(B[mask],target[mask],rcond=None)[0])
    return [*fit(Q),list(fit(m,True))[1]]
for n in (1000,4000):
    b,se=np.array([run(n) for i in range(800)]).transpose(2,0,1,3)
    sd=b.std(0,ddof=1)
    for z in [(abs(b-[1,1,.5])<1.96*se).mean(0),sd/sd[0],se.mean(0)/sd]:
        print(n,z.round(3))
