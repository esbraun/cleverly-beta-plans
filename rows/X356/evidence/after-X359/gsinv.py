"""X356: is the orthonormal rule the same at every coding of units and origins? (8) is solved again in each coding, so its rounding reaches the targets too. DIG rounds the orthonormal columns."""
import sys,os,warnings,numpy as np
from multiprocessing import Pool
import after359 as X,additive as D,fixed as F,measure as M,addform as AF
from scipy.special import expit
DIG=int(os.environ.get("DIG","0"))
def go(t):
    law,out,k,n,s=t;warnings.simplefilter("ignore");f,_=M.draw(law,out,n,np.random.default_rng([s,n]));A,y,span,phi,q,g,T=F.prep(f,law,out);J=np.diag([1,10. if law in M.TWO else 1.,1])
    if law not in M.TWO: J[0,1]=f.age.mean()-50;J[0,2]=f.sex.mean()
    G=[1-g,g];o=[]
    for c in("centred","raw","year","unit","neg"):
        B=J@(np.diag([1,-1.,-3]) if c=="neg" else X.CODE[c]);p=phi@B;h=[-p/G[0][:,None],p/G[1][:,None]];pick=lambda u:np.where((A==1)[:,None] if u[0].ndim==2 else A==1,u[1],u[0]);H=pick(h);e,S=D.solve(y,pick(q),H,np.zeros(3));Q=[expit(q[a]+h[a]@e) for a in(0,1)];L=X.gs(p);Z=p@L
        if DIG: Z=np.round(Z,DIG)
        C=AF.Cof(A,y,Q,Z,G,k,"n")@np.linalg.inv(B@L);Mi=np.linalg.inv(phi.T@phi/n);tau=Q[1]-Q[0];b=Mi@(phi.T@tau/n)-Mi@C.mean(0);E=(phi*(tau-phi@b)[:,None]+(pick([-phi/G[0][:,None],phi/G[1][:,None]]))*(y-pick(Q))[:,None]-C)@Mi.T;o.append((b,E.std(0)/np.sqrt(n)))
    return [max(abs((b-o[0][0])/o[0][1]).max(),abs(se/o[0][1]-1).max()) for b,se in o[1:]]
if __name__=="__main__":
    m=int(sys.argv[1])
    for k in sys.argv[2].split(","):
        with Pool(4) as p: r=np.array(p.map(go,[(l,o,k,1000,s) for l in("score","two") for o in("binary","continuous") for s in range(m)]))
        print(k,"DIG",DIG,"draws",len(r),"raw,year,unit,neg: max",r.max(0),"above 1e-6:",(r>1e-6).sum(0),flush=True)
