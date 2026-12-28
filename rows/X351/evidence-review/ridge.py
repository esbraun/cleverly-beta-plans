"""The hazard walk under scaled_var, design mixed as [k, kA, W+k, A(W+k)] with k = 0 (original), 1000, 10000.
diag: ridge 1e-12 diag(C), the plan's. gram: ridge 1e-12 t G, with G the plug-in design Gram and t = tr(G^-1 C)/p, which a recoding carries along."""
import sys;sys.path[:0]=["../evidence"]
import hazard_rule as h,numpy as np
from multiprocessing import Pool
D=h.D
def go(t):
    k,mode,seed=t;B=np.kron([[k or 1,k],[0,1]],np.eye(2));h.D=lambda *a:D(*a)@B
    G=B.T@np.diag([1.,1,1,1])@B   # stands in for a Gram matrix that carries with the coding
    def gram(c,sigma):
        F=c.reshape(-1,c.shape[-1]);C=F@F.T/F.shape[1];return C+1e-12*np.trace(np.linalg.solve(G,C))/len(C)*G
    if mode=="gram":h.scaled=gram
    return t,h.go((1,"curve","W",1,seed,1.5))[1]
if __name__=="__main__":
    J=[(k,m,s) for m in("diag","gram") for s in(0,1) for k in(0,1000,10000)]
    with Pool(4) as p:
        R=dict(p.imap(go,J))
    for m in("diag","gram"):
        for s in(0,1):
            b=R[0,m,s]
            for k in(0,1000,10000):
                r=R[k,m,s];print(m,s,k,r if len(r)<3 else (round(r[0],10),round(r[1],10),r[2],r[3],f"moves {abs(r[0]-b[0])/b[1]:.1e} SE"))
