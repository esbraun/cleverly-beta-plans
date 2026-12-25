"""Level reversals of the root rule and of the root with the floor, on 400,000 random inputs."""
import numpy as np, math
from scipy.special import expit, logit
from scipy.stats import norm
rng=np.random.default_rng(1); N=400000
def h(x): return np.where(x<=1,np.exp(np.minimum(x,1)),math.e*np.maximum(x,1))
psi=expit(rng.normal(-2,2.5,N)); cv=np.exp(rng.uniform(np.log(.01),np.log(1.),N)); so=cv*np.minimum(psi,1-psi)
kap=np.exp(rng.uniform(np.log(.01),np.log(1.2),N)); t=np.exp(rng.uniform(np.log(.02),np.log(50),N)); sb=t*so; b=sb/kap
r=1-np.exp(rng.uniform(np.log(1e-5),np.log(2),N)); r=np.clip(r,-1,1)
def half(z,side,S=1.):
    b_,sb_=b*S,sb*S
    D=np.abs(expit(logit(psi)+side*z*so/(psi*(1-psi)))-psi); q=b_*(h(z*sb_/b_)-1); se=np.sqrt(np.maximum(0,so**2+sb_**2-2*r*so*sb_))
    j=np.sqrt(np.maximum(0,(q-r*D)**2+(1-r*r)*D*D)); return j,np.maximum(j,D*se/so),z*se
Z=norm.ppf(np.linspace(.8,.995,40))
for side in (-1,1):
    J=np.array([half(z,side) for z in Z]); se=J[:,2]/Z[:,None]
    for k,n in ((0,'joined'),(1,'floor')):
        run=np.maximum.accumulate(J[:,k],0); drop=((run-J[:,k])/(se+1e-300)).max(0); bad=drop>1e-9
        print(side,n,'share with a reversal',bad.mean(),'largest, in se',drop.max(), 'rel',((run-J[:,k])/run).max())
        if bad.any():
            i=np.argsort(-((run-J[:,k])/run).max(0))[:4]; print(np.c_[psi[i],cv[i],kap[i],t[i],r[i]].round(4))
    # strength order of the limit
    G=np.linspace(0,3,121); L=np.array([s*b+half(1.645,side,max(s,1e-12))[1] for s in G]); d=np.diff(L,axis=0)<-1e-12; print('strength reversal',d.any(0).mean(),'min kappa',kap[d.any(0)].min() if d.any() else None)
