"""Fixed-design expectation of the corrected variance on two nodes, homoskedastic residuals; IC_i independent, mean 0."""
import numpy as np,sys
sys.argv=['x'];import oracle as o
def isq(A):
    Y=A.copy();Z=np.broadcast_to(np.eye(A.shape[-1]),A.shape).copy()
    for _ in range(40):Y,Z=.5*(Y+np.linalg.inv(Z)),.5*(Z+np.linalg.inv(Y))
    return Z
def ev(A,D,Om,n,cl=None):
    G=np.einsum('ntp,ntq->pq',A,D)/n;L=np.linalg.solve(G,np.moveaxis(A,1,2))/n
    M=np.einsum('npt,ntq->npq',L,D);V=np.einsum('npt,ts,nqs->npq',L,Om,L)
    if cl is not None:
        g=cl.max()+1;M=np.array([M[cl==k].sum(0) for k in range(g)]);V=np.array([V[cl==k].sum(0) for k in range(g)])
    S=V.sum(0);P=len(S);B=V-V@M.transpose(0,2,1)-M@V+M@S@M.transpose(0,2,1)
    R=isq(np.eye(P)-M);C=(R@B@R.transpose(0,2,1)).sum(0)
    cond=np.abs(V-M@S).max()/np.abs(S).max()
    eg=np.linalg.eigvals(M);
    return S,B.sum(0),C,cond,(eg.real.min(),eg.real.max(),np.abs(eg.imag).max()),np.abs(M.sum(0)-np.eye(P)).max()
rng=np.random.default_rng(4)
def show(nm,r):
    S,B,C,c,e,s=r;d=np.diag
    print(nm,'plain/true',np.round(d(B)/d(S),4),'corrected/true',np.round(d(C)/d(S),4),'|V-MV|',round(c,4),'eig',np.round(e,4),'sumM-I',f'{s:.0e}')
for cell in ('rare10','rare11','dense'):
    w,a,b,y,q1,q2,Z11,Z21,Z22=o.draw(cell,rng);n=o.N
    A=np.zeros((n,2,3));D=np.zeros((n,2,3));A[:,0,0]=Z11;A[:,1,1:]=Z22;D[:,0,0]=Z11;D[:,0,1:]=Z21;D[:,1,1:]=Z22
    show(cell+' Om=[[2,1],[1,1]]',ev(A,D,np.array([[2.,1],[1,1]]),n))
# small two-node design n=60
n=60;z=rng.integers(0,2,n);w=rng.normal(size=n)
A=np.zeros((n,2,3));D=np.zeros((n,2,3));A[:,0,0]=D[:,0,0]=rng.binomial(1,.5,n)-.5;t=rng.binomial(1,.5,n)-.5;A[:,1,1]=t;A[:,1,2]=t*z
D[:,1]=A[:,1];D[:,0,1]=t+.6*w;D[:,0,2]=t*z+.6*w
show('small n=60 two nodes',ev(A,D,np.array([[2.,1],[1,1]]),n))
# one node: homoskedastic => exact; unequal weights and heteroskedastic
A1=np.zeros((n,1,2));A1[:,0]=np.c_[t,t*z];show('one node homosk',ev(A1,A1,np.eye(1),n))
wt=rng.lognormal(0,1,n)[:,None,None];show('one node weighted, homosk',ev(A1*wt,A1,np.eye(1),n))
cl=np.repeat(np.arange(12),5);show('one node, 12 clusters, independent errors',ev(A1,A1,np.eye(1),n,cl))
