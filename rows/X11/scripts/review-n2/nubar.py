# (1) exact small law: nu <= nubar <= nu_diag; (2) sim: point scale vs fold-norm limit scale
import numpy as np
from scipy.special import expit
rng=np.random.default_rng(1)
# exact law: W in {0,1,2,3} equiprobable, g(1|w) known, V=3 fold rules
pw=np.full(4,.25); g1=np.array([.3,.5,.6,.8]); g=np.stack([1-g1,g1],1)
rules=np.array([[1,0,1,1],[1,1,1,0],[0,1,1,1]])  # d_v(w)
V=3; om=np.full(V,1/V)
gstar=np.stack([(rules==a).mean(0) for a in (0,1)],1)
nu2=(pw*(gstar**2/g).sum(1)).sum()
nv2=np.array([(pw/g[np.arange(4),r]).sum() for r in rules])
nubar=(om*np.sqrt(nv2)).sum(); nud=np.sqrt((om*nv2).sum())
print("exact: nu=%.6f nubar=%.6f nu_diag=%.6f"%(np.sqrt(nu2),nubar,nud), np.sqrt(nu2)<=nubar<=nud)
# random check of Minkowski/Jensen over 10000 random laws
bad=0
for _ in range(10000):
    K=rng.integers(2,4); m=rng.integers(2,6); V=rng.integers(2,6)
    pw=rng.dirichlet(np.ones(m)); g=rng.dirichlet(np.ones(K),size=m)*0.9+0.1/K
    rules=rng.integers(0,K,size=(V,m)); om=rng.dirichlet(np.ones(V))
    gs=np.stack([(om[:,None]*(rules==a)).sum(0) for a in range(K)],1)
    nu=np.sqrt((pw*(gs**2/g).sum(1)).sum())
    nv=np.sqrt(np.array([(pw/g[np.arange(m),r]).sum() for r in rules]))
    nb=(om*nv).sum(); nd=np.sqrt((om*nv**2).sum())
    bad+= not (nu<=nb+1e-12 and nb<=nd+1e-12)
print("random laws violating nu<=nubar<=nu_diag:",bad,"of 10000")
# simulation n=2000 V=10
def draw(n,blip0):
    W=rng.normal(size=n); p=expit(0.5*W); A=rng.binomial(1,p); Y=W+A*(blip0+W)+rng.normal(size=n)
    return W,A,Y
def logit_fit(X,y):
    b=np.zeros(X.shape[1])
    for _ in range(25):
        p=expit(X@b); H=X.T@(X*(p*(1-p))[:,None]); b+=np.linalg.solve(H,X.T@(y-p))
    return b
res=[]
for blip0 in (0.1,1.0):
  out=[]
  for r in range(400):
    n=2000;V=10; W,A,Y=draw(n,blip0); fold=rng.permutation(n)%V
    D=np.zeros((n,V),int); gh=np.zeros(n)
    X=np.column_stack([np.ones(n),W])
    for v in range(V):
        tr=fold!=v
        b=logit_fit(X[tr],A[tr]); gh[~tr]=expit(X[~tr]@b)
        Z=np.column_stack([np.ones(n),W,A,A*W]); c=np.linalg.lstsq(Z[tr],Y[tr],rcond=None)[0]
        D[:,v]=(c[2]+c[3]*W>0)
    g1=gh; gA=np.where(A==1,g1,1-g1)
    gs1=D.mean(1); gsA=np.where(A==1,gs1,1-gs1)
    m=gs1**2/g1+(1-gs1)**2/(1-g1); alpha=gsA/gA
    nu2hat=np.mean(2*m-alpha**2)
    nv=np.zeros(V); c=np.zeros(n)
    for v in range(V):
        idx=fold==v; d=D[idx,v]; gd=np.where(d==1,g1[idx],1-g1[idx])
        phi=2/gd-(A[idx]==d)/gA[idx]**2
        nv[v]=np.sqrt(phi.mean()); c[idx]=(1/V)*(n/idx.sum())*(phi-phi.mean())/(2*nv[v])
    nubar=nv.mean(); se=np.sqrt(np.sum(c**2))/n
    out.append(((nubar-np.sqrt(nu2hat))/se, nubar/np.sqrt(nu2hat)-1))
  o=np.array(out); res.append(o)
  print("blip0=%.1f: mean nubar/nuhat-1=%.4f, P(nubar<nuhat)=%.3f, P(t<-1.96)=%.4f, min t=%.2f"%(blip0,o[:,1].mean(),(o[:,0]<0).mean(),(o[:,0]<-1.96).mean(),o[:,0].min()))
