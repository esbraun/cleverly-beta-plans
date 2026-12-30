import numpy as np
from scipy.special import expit
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import SplineTransformer
from sklearn.linear_model import LinearRegression
from cleverly._support import nuisance_class
r=np.random.default_rng(359)
n=500
for k in [100,5]:
    learner=make_pipeline(SplineTransformer(knots=np.linspace(.3,.7,k+1)[:,None],extrapolation='continue',degree=0),LinearRegression(fit_intercept=False))
    print(k,nuisance_class(learner))
    results=[]
    for i in range(600):
        g=r.uniform(.3,.7,n)
        a=r.random(n)<g
        X=np.c_[np.ones(n),r.normal(size=n)]
        y=r.binomial(1,.5,n)
        H=X*np.where(a,1/g,-1/(1-g))[:,None]
        def solve(C):
            b=np.zeros(2)
            for j in range(6):
                q=expit(H@b)
                b+=np.linalg.solve(H.T@(H*(q*(1-q))[:,None]),H.T@(y-q)-C.sum(0))
            t=expit(X@b/g)-expit(-X@b/(1-g))
            M=np.linalg.inv(X.T@X)
            beta=M@X.T@t
            D=(X*(t-X@beta)[:,None]+H*(y-expit(H@b))[:,None]-C)@M
            return expit(H@b),abs(beta)<1.96*np.linalg.norm(D,axis=0)
        q,plain=solve(np.zeros_like(H))
        R=X*(y-q)[:,None]
        C=np.zeros_like(H)
        for p,m,s in [(g,a,1),(1-g,~a,-1)]:
            j=np.searchsorted(np.linspace(.3,.7,k+1)[1:-1],p)
            B=np.eye(k)[j[m]]
            count=B.sum(0)
            avg=(B.T@R[m])/count.clip(min=1)[:,None]
            if i==0:
                pred=learner.fit(p[m,None],R[m]).predict(p[:,None])
                print(np.max(abs(pred-avg[j])).round(4))
            C+=s*avg[j]*((m-p)/p)[:,None]
        results.append(np.r_[plain,solve(C)[1]])
    print(np.mean(results,0).round(3))
