"""One-node slope with clusters: expected reported variance / truth, exact in the errors (no simulation of e)."""
import numpy as np
from cleverly.inference.cluster import influence_variance, influence_covariance
rng=np.random.default_rng(9)
def ratio(cl,a,rho,w=None):
    n=len(cl);J=cl.max()+1;w=np.ones(n) if w is None else w/np.mean(w)
    z=a-(w@a)/n; G=(w*z*z).sum()/n
    M=np.bincount(cl,w*z*z)/n/G; s=np.bincount(cl)/n
    # draws of e: 4000, paired across the three forms
    R=4000;b=np.empty(R);v=np.empty((R,3));f=(1-M)**-.5;g=f*(1-s)*np.sqrt(J/(J-1))
    for r in range(R):
        e=np.sqrt(1-rho)*rng.normal(size=n)+np.sqrt(rho)*rng.normal(size=J)[cl]
        b[r]=(w*z)@e/n/G; ic=w*z*(e-z*b[r])/G
        v[r]=[influence_variance(ic*q[cl],cl) for q in (np.ones(J),f,g)]
    L=w*z/G/n; true=(1-rho)*np.sum(L**2)+rho*np.sum(np.bincount(cl,L)**2)
    c=influence_covariance(np.c_[ic*g[cl],ic],cl)[0,0] if np.allclose(w,1) else np.nan
    return v.mean(0)/true, v[-1,2]/c if c==c else c, (v.std(0)/true/np.sqrt(R)).max()
D={'20 equal':np.full(20,20),'16x10+4x60':np.r_[np.full(16,10),np.full(4,60)],'200x5':np.full(200,5),'200 unequal':np.r_[np.full(180,3),np.full(20,23)]}
for k,sz in D.items():
    cl=np.repeat(np.arange(len(sz)),sz);n=len(cl)
    print(k,'balanced: shipped, plan rev1, rescaled',[x if np.isscalar(x) else x.round(3) for x in ratio(cl,rng.binomial(1,.5,n)*1.,.3)])
    if len(sz)==200:
        a=np.ones(n);a[[np.flatnonzero(cl==g)[0] for g in rng.choice(200,9,replace=False)]]=0
        print(k,'thin 9 rows',[x if np.isscalar(x) else x.round(3) for x in ratio(cl,a,.3)])
