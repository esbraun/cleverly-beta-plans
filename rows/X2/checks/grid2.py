import numpy as np
from scipy.special import expit
rng=np.random.default_rng(7)
def draw(L,sc=0.7,gam=0.8,alpha=0.5,beta=1.0,tau=1.0,sv=0.0,dl=0.0,M=200,m=20,kap=2.0):
    Z=np.linspace(-1.5,1.5,L); out=[]
    for h in range(L):
        for j in range(2):
            c=rng.normal(0,sc); V=rng.normal(0,1.0) if sv else 0.0
            W1=c+rng.normal(size=M); W2=rng.normal(size=M); W3=rng.binomial(1,.5,M)
            g=expit(-0.2+0.5*W1-0.4*W2+0.3*W3+0.3*Z[h])
            A=rng.binomial(1,g)
            eff=tau+alpha*Z[h]+beta*W1+dl*V
            Q0=kap*Z[h]+W1+0.5*W2+0.5*W3+0.5*V
            Y=Q0+eff*A+rng.normal(size=M)
            p=np.exp(gam*W1); p/=p.sum(); idx=rng.choice(M,size=m,p=p); w=0.5/(m*p[idx])
            QA=Q0[idx]+eff[idx]*A[idx]; H=A[idx]/g[idx]-(1-A[idx])/(1-g[idx])
            out.append((2*h+j,w,H*(Y[idx]-QA)+eff[idx]))
    psu=np.concatenate([[r[0]]*len(r[1]) for r in out]); w=np.concatenate([r[1] for r in out]); D=np.concatenate([r[2] for r in out])
    psi=np.sum(w*D)/w.sum(); n=len(w); IC=n*w/w.sum()*(D-psi)
    S=np.bincount(psu,IC); J=len(S)
    return psi,np.var(IC,ddof=1)/n,J*np.var(S,ddof=1)/n**2,np.sum((S[0::2]-S[1::2])**2)/n**2
for kw in ({'alpha':2.0,'sc':1.2},{'alpha':2.5,'sc':1.2},{'alpha':2.5,'sc':1.5},{'alpha':3.0,'sc':1.5},{'alpha':2.5,'sc':1.0,'sv':1,'dl':1.0}):
    r=np.array([draw(31,**kw) for _ in range(200)]); sd=r[:,0].std(ddof=1)
    print(kw,'iid/str',round(np.sqrt(r[:,1].mean()/r[:,3].mean()),3),'cl/str',round(np.sqrt(r[:,2].mean()/r[:,3].mean()),3),'strSE/sd',round(np.sqrt(r[:,3].mean())/sd,3),'bias/sd',round((r[:,0].mean()-1)/sd,2))
