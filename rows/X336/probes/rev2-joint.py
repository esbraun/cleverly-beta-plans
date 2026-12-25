"""Size of the joint law drawn through the form; T1 algebra; within-unit multipliers."""
import os; os.environ["OMP_NUM_THREADS"]="1"
import sys; sys.path.insert(0,"/tmp/x336")
import numpy as np
from types import SimpleNamespace as NS
from scipy import stats
from cleverly.inference._projection_leverage import correct, ScorePiece, PooledCovariance
from cov3 import mult
J=80
def setup(X,w,psu,kind,H,rs=None,Mrow=None,rep=True):
    n,p=X.shape; WX=w[:,None]*X; G=X.T@WX/n; rng=np.random.default_rng(5)
    M,sc=mult(kind,J,H,rng); R=M.shape[1]; rs=np.ones(R) if rs is None else rs
    MM=M[psu] if Mrow is None else Mrow(M[psu]); rw=NS(multipliers=MM,scale=sc,rscales=rs,mse=True)
    c=correct([ScorePiece(X[:,None,:],w[:,None],np.ones((n,1)),np.ones((n,1)),PooledCovariance(np.eye(1)),np.eye(p))],G,n,cluster=psu,replicates=rw if rep else None)
    P=np.linalg.solve(X.T@WX,WX.T); return c,P,np.eye(n)-X@P,(MM-1)*np.sqrt(sc*rs)
def size(name,X,w,psu,kind,H,T,rs=None):
    rng=np.random.default_rng(3); c,P,Mr,L=setup(X,w,psu,kind,H,rs); n=len(psu); q=len(T)
    F=np.stack([(L.T*c.curve[:,j])/n@Mr for j in T]) # q,R,n
    a=np.sum(L**2,1); K1=P.T*1.0
    VA=(K1*a[:,None]).T@K1; VA=VA[np.ix_(T,T)]; V=(P@P.T)[np.ix_(T,T)]; root=np.linalg.cholesky(VA)
    B=P[T]; scale=root@np.linalg.inv(np.linalg.cholesky(V))
    def draw(N):
        y=rng.normal(size=(n,N)); b=(scale@(B@y)).T
        D=np.einsum("qrn,nN->Nqr",F,y,optimize=True); return b,D@np.swapaxes(D,1,2)
    N=20000; b,_=draw(N); _,S=draw(N); 
    b0,S0=draw(N); st=np.einsum("Nq,Nqr,Nr->N",b0,np.linalg.inv(S0),b0)
    # reference: b independent of S (what the plan's law needs), whitened by VA or by V
    g=rng.normal(size=(N,q)); Si=np.linalg.inv(S)
    w_=g/np.linalg.norm(g,axis=1,keepdims=True)
    for lab,rt in (("VA",root),("V",np.linalg.cholesky(V))):
        z=w_@rt.T; infl=np.einsum("Nq,Nqr,Nr->N",z,Si,z)
        grid=np.quantile(st,np.linspace(.8,.9999,400)); pv=np.array([np.mean(stats.chi2.sf(t/infl,q)) for t in grid])
        nu=40; hot=stats.f.sf(grid*(nu-q+1)/(nu*q),q,nu-q+1)
        out=[]
        for al in (.05,.01):
            p=np.maximum.reduce([pv,hot,stats.chi2.sf(grid,q)]); i=np.argmax(p<=al); out.append(np.mean(st>=grid[i]) if p.min()<=al else 0)
        print(name,"whitened by",lab,"size .05 -> %.4f, .01 -> %.4f"%tuple(out),"| Hotelling(40) alone %.4f"%np.mean(st>=grid[np.argmax(hot<=.05)]))
rng=np.random.default_rng(1); per=rng.integers(3,12,J); psu=np.repeat(np.arange(J),per); n=psu.size; x=rng.normal(size=n)
v=np.isin(psu,np.arange(8))*1.; X=np.column_stack([np.ones(n),x,v]); w1=np.ones(n); w=np.exp(rng.normal(0,.5,n))
size("equal weights, fill",X,w1,psu,"JKn",2,[1,2]); size("lognormal weights, fill",X,w,psu,"JKn",2,[1,2])
size("fpc .7, fill",X,w,psu,"JKn",2,[1,2],rs=np.full(J,.3))
v1=np.isin(psu,np.arange(0,8))*1.; v2=np.isin(psu,np.arange(8,16))*1.; size("two filled levels",np.column_stack([np.ones(n),v1,v2]),w,psu,"JKn",2,[1,2])
# T1: JK1 form against clustered curve's variance
def t1(per,name,w=None):
    psu=np.repeat(np.arange(J),per); n=psu.size; rng=np.random.default_rng(2); v=(psu<7)*1.; x=rng.normal(size=n); y=rng.normal(size=n); w=np.ones(n) if w is None else w(n)
    for lab,X in (("1,V",np.column_stack([np.ones(n),v])),("1,V,x",np.column_stack([np.ones(n),v,x]))):
        out=[]
        for rep in (True,False):
            c,P,Mr,L=setup(X,w,psu,"JK1",2,rep=rep); e=Mr@y; cur=c.curve*e[:,None]
            if rep: D=L.T@cur/n; out.append(np.sum(D**2,0))
            else:
                t=np.stack([np.bincount(psu,k) for k in cur.T],1); t=t-t.mean(0)*0; m=J; 
                from cleverly.inference.cluster import influence_variance
                out.append([influence_variance(cur[:,j],psu) for j in range(cur.shape[1])])
        print("T1",name,lab,"rel diff",np.abs(np.array(out[0])/out[1]-1))
p=np.full(J,10); t1(p,"all equal"); p2=rng.integers(5,20,J); p2[:7]=10; t1(p2,"thin equal, dense unequal"); t1(rng.integers(5,20,J),"all unequal")
# multipliers calibrated in each replicate to totals of (1,x,v): expectation of the form over V_A
def rake(X,w):
    def f(M):
        out=M.copy(); A=X*w[:,None]; tot=A.sum(0)
        for r in range(M.shape[1]):
            Wr=M[:,r]; G=(A*Wr[:,None]).T@X; out[:,r]=Wr*(1+X@np.linalg.solve(G,tot-A.T@Wr))
        return out
    return f
z=np.column_stack([np.ones(n),x+rng.normal(size=n),(psu%7==0)*1.])
c,P,Mr,L=setup(X,w,psu,"JKn",2,Mrow=rake(z,w)); 
a=np.sum(np.stack([np.bincount(psu,L[:,r],J)/np.bincount(psu) for r in range(L.shape[1])],1)**2,1)[psu]
for j in range(3): F=(L.T*c.curve[:,j])/n@Mr; print("calibrated multipliers b%d E/V_A %.4f"%(j,np.sum(F*F)/np.sum(a*P[j]**2)))
