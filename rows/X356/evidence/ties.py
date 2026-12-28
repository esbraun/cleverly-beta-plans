"""X356: is the canonical basis unique? Largest difference of its columns over random recodings of the whole basis and over changes of unit
and origin of each term, and over orders of the rows, by design. Designs with an exact tie depend on the declaration under the first only. python ties.py"""
import numpy as np,canon as C
r=np.random.default_rng(0);n=600;one=np.ones(n);g=np.arange(n)
def dum(k,ix): return np.column_stack([(ix==j).astype(float) for j in range(k)])
D={"1, V":np.column_stack([one,r.normal(size=n)]),"1, V, V2, V3":(lambda v:np.column_stack([one,v,v**2,v**3]))(r.normal(size=n)),"factor of 3, equal groups":dum(3,g%3),"factor of 6, equal groups":dum(6,g%6),
"factor of 4, unequal":dum(4,r.choice(4,n,p=[.1,.2,.3,.4])),"two balanced binaries":np.column_stack([one,g%2,(g//2)%2]),"symmetric V":np.column_stack([one,np.r_[-(v:=r.normal(size=n//2)),v]]),"no constant: V, W":r.normal(size=(n,2)),"calendar year":np.column_stack([one,r.integers(2010,2020,n)]),"two normals and a factor":np.column_stack([one,r.normal(size=(n,2)),dum(3,g%3)[:,1:]]),"skewed binary":np.column_stack([one,g<9]),"one term, not constant":r.normal(size=n)[:,None],"one term":one[:,None]*2}
for k,X in D.items():
    for lab,w in(("",one),("weights",np.exp(r.normal(size=n))),("zeros",(g%7!=0)*1.)):
        base=X@C.canon(X,w);p=X.shape[1];full=[];unit=[];perm=[]
        hold=np.linalg.lstsq(X,one,rcond=None);has=np.abs(X@hold[0]-one).max()<1e-9
        for s in range(200):
            q=np.random.default_rng(s);D0=np.diag(10**q.uniform(-2,2,size=p));B=q.normal(size=(p,p))@D0
            if np.linalg.cond(B)<1e6: Y=X@B;full.append(np.abs(Y@C.canon(Y,w)-base).max())
            Y=X@D0+(q.normal(size=p)*np.diag(D0)*(np.ptp(X,axis=0)>0) if has else 0)
            if np.linalg.cond(Y/np.linalg.norm(Y,axis=0))<1e6: unit.append(np.abs(Y@C.canon(Y,w)-base).max())
            o=q.permutation(n);perm.append(np.abs(X[o]@C.canon(X[o],w[o])-base[o]).max())
        orth=np.abs((w/w.mean()*base.T)@base/n-np.eye(p)).max();print(f"{k:26s}{lab:8s} any recoding ({len(full)}) {max(full):.0e} | units and origins ({len(unit)}) {max(unit):.0e} | row orders {max(perm):.0e} | orthonormal {orth:.0e}, constant first {np.ptp(base[:,0])<1e-10}")
