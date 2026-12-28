"""X356: is the canonical basis unique? Largest difference of its columns over random recodings, by design, exact ties included. python ties.py"""
import numpy as np,canon as C
r=np.random.default_rng(0);n=600;one=np.ones(n);g=np.arange(n)
def dum(k,ix): return np.column_stack([(ix==j).astype(float) for j in range(k)])
D={"1, V":np.column_stack([one,r.normal(size=n)]),"1, V, V2, V3":(lambda v:np.column_stack([one,v,v**2,v**3]))(r.normal(size=n)),"factor of 3, equal groups":dum(3,g%3),"factor of 6, equal groups":dum(6,g%6),
"factor of 4, unequal":dum(4,r.choice(4,n,p=[.1,.2,.3,.4])),"two balanced binaries":np.column_stack([one,g%2,(g//2)%2]),"symmetric V":np.column_stack([one,np.r_[-(v:=r.normal(size=n//2)),v]]),"no constant: V, W":r.normal(size=(n,2)),"calendar year":np.column_stack([one,r.integers(2010,2020,n)]),"one term":one[:,None]*2}
for k,X in D.items():
    for lab,w in(("",one),("weights",np.exp(r.normal(size=n)))):
        base=X@C.canon(X,w);p=X.shape[1];m=[]
        for s in range(200):
            q=np.random.default_rng(s);B=q.normal(size=(p,p))*10**q.uniform(-2,2,size=p)
            if np.linalg.cond(B)>1e6: continue
            Y=X@B;m.append(np.abs(Y@C.canon(Y,w)-base).max())
        orth=np.abs((w/w.mean()*base.T)@base/n-np.eye(p)).max();print(f"{k:28s}{lab:8s} recodings {len(m)}, largest difference {max(m):.1e}, orthonormal to {orth:.0e}, constant first {np.ptp(base[:,0])<1e-10}")
