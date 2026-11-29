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
    return psi,np.mean(D),n
    return psi,np.mean(D),n
r=np.array([draw(31,alpha=2.0,sc=1.2) for _ in range(200)])
print("weighted SD",r[:,0].std(ddof=1).round(3),"unweighted oracle mean bias",(r[:,1].mean()-1).round(3),"unweighted SD",r[:,1].std(ddof=1).round(3),"bias/SD",((r[:,1].mean()-1)/r[:,1].std(ddof=1)).round(2))
