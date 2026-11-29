import numpy as np
from scipy.special import expit
rng=np.random.default_rng(1)
def draw(L,sb=1.0,sc=0.7,kap=2.0,gam=0.8,alpha=0.5,beta=1.0,tau=1.0,M=200,m=20):
    Z=np.linspace(-1.5,1.5,L)
    rows=[]
    for h in range(L):
        for j in range(2):
            c=rng.normal(0,sc); b=rng.normal(0,sb)
            W1=c+rng.normal(size=M); W2=rng.normal(size=M); W3=rng.binomial(1,.5,M)
            g=expit(-0.2+0.5*W1-0.4*W2+0.3*W3+0.3*Z[h])
            A=rng.binomial(1,g)
            eff=tau+alpha*Z[h]+beta*W1
            Q0=kap*Z[h]+W1+0.5*W2+0.5*W3
            Y=Q0+eff*A+b+rng.normal(size=M)
            p=np.exp(gam*W1); p/=p.sum()
            idx=rng.choice(M,size=m,p=p)
            w=0.5/(m*p[idx])
            QA=Q0[idx]+eff[idx]*A[idx]
            H=A[idx]/g[idx]-(1-A[idx])/(1-g[idx])
            D=H*(Y[idx]-QA)+eff[idx]
            rows.append((h,2*h+j,w,D))
    h=np.concatenate([[r[0]]*len(r[2]) for r in rows]); psu=np.concatenate([[r[1]]*len(r[2]) for r in rows])
    w=np.concatenate([r[2] for r in rows]); D=np.concatenate([r[3] for r in rows])
    psi=np.sum(w*D)/w.sum(); n=len(w); wt=n*w/w.sum(); IC=wt*(D-psi)
    viid=np.var(IC,ddof=1)/n
    S=np.bincount(psu,IC); J=len(S); vcl=J*np.var(S,ddof=1)/n**2
    vst=np.sum((S[0::2]-S[1::2])**2)/n**2
    return psi,viid,vcl,vst
for L in (31,):
  for kw in ({},{'alpha':1.0},{'sc':0.4,'sb':0.5},{'sb':2.0}):
    res=np.array([draw(L,**kw) for _ in range(300)])
    psi=res[:,0]; sd=psi.std(ddof=1)
    print(kw,'bias/sd',round((psi.mean()-1)/sd,3),'sd',round(sd,4),
      'iid/str',round(np.mean(np.sqrt(res[:,1]))/np.mean(np.sqrt(res[:,3])),3),
      'cl/str',round(np.mean(np.sqrt(res[:,2]))/np.mean(np.sqrt(res[:,3])),3),
      'str SE/sd',round(np.mean(np.sqrt(res[:,3]))/sd,3))
