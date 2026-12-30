import sys,numpy as np; sys.path.insert(0,"/home/user/runs/rev"); from own import *
from cleverly.estimators import targeting as T
S=[]
o=T.solve_bounded_mechanism
def cap(a,raw,basis,w,**k):
    f=o(a,raw,basis,w,**k); S.append((a,raw,basis,w,k["bounds"],f)); return f
T.solve_bounded_mechanism=cap
def Phi(eta,lo,hi):
    a,b=logit(lo),logit(hi); m=np.clip(eta,a,b); return np.logaddexp(0,m)+lo*np.minimum(eta-a,0)+hi*np.maximum(eta-b,0)
def root(a,raw,X,w,lo,hi):
    w=w/w.sum(); off=logit(raw); F=lambda b:w@(Phi(off+X@b,lo,hi)-a*(off+X@b)); b=np.zeros(X.shape[1]); lam=1e-10
    for i in range(500):
        p=expit(off+X@b); m=np.clip(p,lo,hi); g=X.T@(w*(m-a)); 
        if abs(g).max()<1e-14: break
        v=w*p*(1-p)*((p>lo)&(p<hi)); H=(X.T*v)@X
        while True:
            st=-np.linalg.solve(H+lam*np.eye(len(b)),g)
            if F(b+st)<=F(b)+1e-4*g@st or lam>1e8: b=b+st; lam=max(lam/10,1e-14); break
            lam=max(lam*10,1e-12)
    return b,abs(g).max(),i
for law in sys.argv[1].split(","):
  for n in map(int,sys.argv[2].split(",")):
    for s in range(int(sys.argv[3])):
        S.clear(); r=lib(draw(law,n,s),"estimated"); a,raw,X,w,(lo,hi),f=S[-1]
        b,g,i=root(a,raw,X,w,lo,hi); z=X@f.epsilon if False else None
        print(law,n,s,"cols",X.shape[1],"lib conv",f.converged,f.failure,"it",f.n_iter,"max|score| %.1e"%abs(np.asarray(f.score)).max(),"|eps| %.2g"%abs(f.epsilon).max(),"raw out",int(((raw<lo)|(raw>hi)).sum()),"| own score %.1e it %d |b| %.2g"%(g,i,abs(b).max()),"max|g_lib-g_own| %.1e"%abs(np.clip(f.propensity,lo,hi)-np.clip(expit(logit(raw)+X@b),lo,hi)).max(),"whole fit converged",r.fluctuations["effect_modification"].reduction.converged)
