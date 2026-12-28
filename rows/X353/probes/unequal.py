"""One visit, 2 to 4 strata with their own size, policy share q, treated share g and hazard. The share of samples in which the
cell has no event and its hidden error is over the reach of the bound; the allowance is .025. Known g."""
import numpy as np
from joblib import Parallel,delayed
A=.025
def wf(v):
    v=np.sort(v[v>0])[::-1]; m=len(v)
    if m==0: return 1.
    k=np.arange(1,m+1); lam=np.exp((np.log(A)+np.cumsum(np.log(v)))/k); ok=np.append(lam[:-1]>=v[1:],True); j=int(np.argmax(ok)); return float((v[:j+1]-lam[j]).sum()/v.sum())
def h(m): return 1-A**(1/m) if m else 1.
def law(seed,static,D=400):
    r=np.random.default_rng([seed,static]); J=r.integers(2,5); p=r.dirichlet(np.ones(J)); q=np.ones(J) if static else np.exp(r.uniform(np.log(.003),0,J)); g=np.exp(r.uniform(np.log(.003),np.log(.5),J)); d=np.exp(r.uniform(np.log(.003),np.log(.9),J)); N=r.choice([500,2000,8000])
    pe=float(np.exp(-(N*p*g*d).sum())); err=(p*q*d).sum()
    if pe<.002: return None
    m=r.poisson(N*p*g*(1-d),(D,J)); mass=p*q; o=np.argsort(-q); out=[]
    for mm in m:
        M=mass.sum(); a=(mm*q/g).sum()/N; T=max(a,M); C=np.repeat(q/g,mm); Q=np.repeat(q,mm); k=mm.sum()
        cm=np.cumsum(mm[o]); cM=np.cumsum(mass[o]); ca=np.cumsum((mm*q/g)[o])/N; hh=np.array([h(x) for x in cm])
        out.append((h(k)*T,max((hh*cM).max(),(hh*ca).max()),wf(C)*T,wf(Q)*T,k,C.sum()**2/(C**2).sum() if k else 0))
    X=np.array(out); return np.r_[static,pe,pe*((err>X[:,:4]*(1+1e-9))&((X[:,5:6]>=20)|(static==0))).mean(0),np.median(X[:,1:4]/X[:,:1],0),np.median(X[:,4])]
import sys
R=[x for x in Parallel(4)(delayed(law)(s,st) for st in (0,1) for s in range(3000)) if x is not None]; R=np.array(R)
for st in (0,1):
    S=R[R[:,0]==st]; print("static plan, misses labelled supported (Kish count of 20 or more)" if st else "policy",len(S))
    for i,nm in enumerate(["unweighted","cuts by share","weighted limit on C","weighted limit on share"]):
        e=S[:,2+i]; w=np.ones(len(S)) if i==0 else S[:,5+i]; print(f"{nm:26s} worst {e.max():.3f}  laws over .03: {(e>.03).sum():4d}  over .05: {(e>.05).sum():4d}  length: median {np.median(w):.2f}, 95% {np.quantile(w,.95):.2f}")
