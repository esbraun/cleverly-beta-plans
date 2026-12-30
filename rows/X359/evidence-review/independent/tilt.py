import numpy as np
from scipy.special import expit,logit
from cleverly.fluctuation.mechanism import solve_bounded_mechanism
r=np.random.default_rng(359)
for n in [600,1000,4000]:
    lo=5/(np.sqrt(n)*np.log(n))
    rows=[]
    for i in range(200):
        v,w=r.normal(size=(2,n))
        g=expit(.6*v-.4*w)
        a=(r.random(n)<g).astype(float)
        g=g.clip(lo,1-lo)
        H=np.c_[1/g,1/(1-g),np.ones(n),g,g*g]
        X=np.linalg.qr(H)[0]*np.sqrt(n)
        b=np.zeros(5)
        for j in range(40):
            p=expit(logit(g)+X@b)
            S=X.T@(a-p)/n
            if abs(S).max()<1e-12: break
            b+=np.linalg.lstsq(X.T@(X*(p*(1-p))[:,None])/n,S,rcond=None)[0]
        if abs(S).max()>1e-10: continue
        z=p.clip(lo,1-lo)
        fit=solve_bounded_mechanism(a,g,X,np.ones(n),bounds=(lo,1-lo))
        F=lambda q: abs(X.T@(a-q)/n).max()
        rows.append([F(z),F(fit.propensity),abs(z-fit.propensity).max()])
    x=np.array(rows)
    print(n,len(x),(x>1e-8).sum(0),x.max(0).round(5))
