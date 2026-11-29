import numpy as np
from scipy.special import expit
from scipy.linalg import hadamard
from scipy.stats import norm
rng=np.random.default_rng(3)
L=31; R=32; Hd=hadamard(R)[:,1:L+1]
def draw(alpha=2.0,sc=1.2,gam=0.8,beta=1.0,M=200,m=20,K=3):
    Z=np.linspace(-1.5,1.5,L); out=[]
    cuts=norm.ppf(np.arange(1,K)/K)*np.sqrt(1+sc**2)
    for h in range(L):
        for j in range(2):
            c=rng.normal(0,sc); W1=c+rng.normal(size=M); W2=rng.normal(size=M); W3=rng.binomial(1,.5,M)
            g=expit(-0.2+0.5*W1-0.4*W2+0.3*W3+0.3*Z[h]); A=rng.binomial(1,g)
            eff=1+alpha*Z[h]+beta*W1; Q0=2*Z[h]+W1+0.5*W2+0.5*W3; Y=Q0+eff*A+rng.normal(size=M)
            p=np.exp(gam*W1); p/=p.sum(); idx=rng.choice(M,size=m,p=p); w=0.5/(m*p[idx])
            H=A[idx]/g[idx]-(1-A[idx])/(1-g[idx])
            out.append((h,j,w,H*(Y[idx]-Q0[idx]-eff[idx]*A[idx])+eff[idx],np.searchsorted(cuts,W1[idx])))
    hh=np.concatenate([[r[0]]*len(r[2]) for r in out]); jj=np.concatenate([[r[1]]*len(r[2]) for r in out])
    w=np.concatenate([r[2] for r in out]); D=np.concatenate([r[3] for r in out]); cl=np.concatenate([r[4] for r in out])
    Ntot=w.sum()  # use Horvitz total as stand-in pop size scale; pop shares 1/K
    def ps(wt): 
        out=wt.copy(); T=wt.sum()
        for c in range(K): s=cl==c; out[s]=wt[s]*(T/K)/wt[s].sum()
        return out
    wps=ps(w); psi=np.sum(wps*D)/wps.sum(); n=len(w); IC=n*wps/wps.sum()*(D-psi)
    mult=np.where(jj[:,None]==0,1+Hd[:,hh].T,1-Hd[:,hh].T)  # n x R  (2 or 0)
    t0=IC.mean()
    # recalibrated
    mrec=np.column_stack([ps(w*mult[:,r])/wps for r in range(R)])
    v_rec=np.mean(((mrec*IC[:,None]).mean(0)-t0)**2)
    v_not=np.mean(((mult*IC[:,None]).mean(0)-t0)**2)
    return psi,v_rec,v_not
for beta in (1.0,2.0,3.0):
    r=np.array([draw(beta=beta) for _ in range(150)]); sd=r[:,0].std(ddof=1)
    print('beta',beta,'rec SE/sd',round(np.sqrt(r[:,1].mean())/sd,3),'not/rec',round(np.sqrt(r[:,2].mean()/r[:,1].mean()),3))
