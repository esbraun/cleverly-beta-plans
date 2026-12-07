"""X151-F1 rev 3: V3 against V3a (arm leverage) on mix6 and ctk6, Hajek arm means."""
import numpy as np, zlib, sys
from scipy import stats
sys.path.insert(0,'.')
import cand3 as c
def run(design,law,rho,R=4000):
    out=[]
    for i in range(R):
        rng=np.random.default_rng((zlib.crc32(f"a{design}{law}{rho}".encode())*10000+i)%2**32)
        m=c.DESIGNS[design](rng); J=m.size; n=m.sum(); cl=np.repeat(np.arange(J),m)
        b=rng.normal(size=J)[cl]; y=np.sqrt(rho)*b+np.sqrt(1-rho)*rng.normal(size=n)
        k=int(law[3:]); Ac=np.zeros(J,bool); Ac[rng.permutation(J)[:k]]=True
        A=rng.random(n)<np.where(Ac[cl],0.9,0.02)
        p1=A.mean(); mu1=y[A].mean(); mu0=y[~A].mean()
        ic=np.where(A,(y-mu1)/p1,-(y-mu0)/(1-p1))
        s=m/n; S=np.bincount(cl,ic,minlength=J)
        v3=(J-1)/J*np.sum((S/(1-s))**2)/n**2
        S1=np.bincount(cl,ic*A,minlength=J); S0=np.bincount(cl,ic*~A,minlength=J)
        s1=np.bincount(cl,A.astype(float),minlength=J)/A.sum(); s0=np.bincount(cl,(~A).astype(float),minlength=J)/(~A).sum()
        v3a=(J-1)/J*np.sum((S1/(1-s1)+S0/(1-s0))**2)/n**2
        out.append((mu1-mu0,v3,v3a))
    o=np.array(out); est=o[:,0]
    for j,nm in ((1,"V3"),(2,"V3a")):
        se=np.sqrt(o[:,j]); print(design,law,rho,nm,"ratio %.3f cov(normal) %.3f"%(np.sqrt(np.mean(se**2))/est.std(), np.mean(np.abs(est)<=1.96*se)))
run("equal100","mix6",0.1); run("equal100","mix6",0.0); run("equal100","ctk6",0.1)
