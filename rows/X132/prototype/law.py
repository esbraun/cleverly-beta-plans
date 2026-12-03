import numpy as np, sys
from sklearn.linear_model import LogisticRegression
rng=np.random.default_rng(0)
N=400000; J=10
def law(n,rng,a0,b,c):
    W=rng.normal(size=(n,2))
    lp=a0+b*W[:,0]+b*W[:,1]+c*W[:,0]*W[:,1]
    return W,1/(1+np.exp(-lp))
for a0,b,c in [(-1.0,0.8,0.8),(-1.5,0.8,1.0),(-1.0,1.0,1.2),(-0.5,0.7,1.0)]:
    W,pi=law(N,rng,a0,b,c); A=(rng.random(N)<pi)*1.
    m=LogisticRegression(C=np.inf,max_iter=2000).fit(W,A); pb=m.predict_proba(W)[:,1]
    # recal slope population
    lg=np.log(pb/(1-pb)); s=LogisticRegression(C=np.inf).fit(lg[:,None],A).coef_[0,0]
    out=[]
    for arm in (1,0):
        sc=pb if arm else 1-pb; p0=pi if arm else 1-pi
        e=np.quantile(sc,np.linspace(0,1,J+1)); bi=np.clip(np.searchsorted(e[1:-1],sc),0,J-1)
        mj=np.bincount(bi,p0/sc-1,J)/N; vj=np.bincount(bi,(1-sc)/sc,J)/N
        lam1=(mj**2/vj).sum()  # per-row noncentrality
        cal=np.mean((np.bincount(bi,p0,J)/np.bincount(bi,minlength=J))[bi]/sc-1)  # rough
        out.append((np.round(mj/np.sqrt(vj),3), round(lam1,4)))
    print(a0,b,c,"slope",round(s,3),"pi range q01,q99",np.round(np.quantile(pb,[.01,.99]),3),"min pb",pb.min().round(4))
    for o in out: print("   z-per-sqrt(n) by bin",o[0],"lam/n",o[1])
