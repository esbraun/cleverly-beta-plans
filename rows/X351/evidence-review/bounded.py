"""The coding-free default test on the bounded walk (step_bound 0.05, line search), at tol 1e-10 and at a loose tol."""
import numpy as np,hard_bounded as hb,prototype
from multiprocessing import Pool
from cleverly.fluctuation import _score as S
class M:
    def __getattr__(s,k): return getattr(S,k)
def go(t):
    kind,seed,tol,fixd=t;y,q0,p,c,g,wt,a=hb.make(kind,seed);out=[]
    for code in(np.eye(3),np.array([[1,50.,-1.1],[0,10,0],[0,0,3.4]])):
        H=c@code;T=prototype.whiten(H,wt);L=np.sqrt(((H@T)**2).sum(1).max());m=M()
        W=[None]
        cur=hb.InitialFit(q0,{1.:q0,0.:q0}).shrunk(.9995);V=prototype.whiten(H,wt*cur.observed*(1-cur.observed))
        def rel(s,sc): return (L*np.linalg.norm(T.T@s) if fixd else max(S.relative_score(s,sc),np.linalg.norm(V.T@s)))*1e-10/tol
        m.relative_score=rel;hb.S=m
        sm=hb.Submodel(H,{1.:p@code/g[:,None],0.:-(p@code)/(1-g)[:,None]},("a","b","c"),"effect_modification");out.append(hb.bounded(y,hb.InitialFit(q0,{1.:q0,0.:q0}),sm,wt,"info"))
    return t,out
if __name__=="__main__":
    R={}
    with Pool(4) as p:
        for t,o in p.imap(go,[(k,s,tol,f) for k in("binary","rare","overlap","weights","wide","onerow") for tol in(1e-10,1e-3) for f in(0,1) for s in range(16)],4): R.setdefault((t[0],t[2],t[3]),[]).append(o)
    for (k,tol,f),v in R.items(): print(k,tol,"fixed" if f else "plan","converged",sum(x[1] for o in v for x in o),"of 32, codings move a prediction by up to %.0e, steps max %d"%(max(abs(o[0][0]-o[1][0]).max() for o in v),max(x[2] for o in v for x in o)))
