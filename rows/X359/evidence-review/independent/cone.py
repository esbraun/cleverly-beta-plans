import numpy as np
from scipy.special import expit
r=np.random.default_rng(359)
for n in (300,1000,4000):
    count=np.zeros(4,int)
    for i in range(1000):
        w=r.normal(size=n)
        g=expit(w)
        a=r.random(n)<g
        y=(r.random(n)<.08).astype(float)
        v=(r.random(n)<.3).astype(int)
        X=np.eye(2)[v]
        H=X*np.where(a,1/g,-1/(1-g))[:,None]
        t=H.T@y
        lo=H.clip(max=0).sum(0)
        hi=H.clip(min=0).sum(0)
        def bad(t): return np.any((t<=lo)|(t>=hi))
        if bad(t):
            count[0]+=1
            continue
        l,u=np.full(2,-50.),np.full(2,50.)
        for j in range(46):
            b=(l+u)/2
            z=H.T@expit(-2.44+H@b)<t
            l[z]=b[z]
            u[~z]=b[~z]
        R=X*(y-expit(-2.44+H@b))[:,None]
        for k,d in enumerate((3,1,0),1):
            B=np.vander(g,d+1)
            C=0.
            for m,p,s in [(a,g,1),(~a,1-g,-1)]:
                C+=s*((m-p)/p)@B@np.linalg.lstsq(B[m],R[m],rcond=None)[0]
            count[k]+=bad(t-C)
    print(n,count)
