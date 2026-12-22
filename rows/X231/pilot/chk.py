import p2,numpy as np
from p2 import *
rng=np.random.default_rng(5)
n,Pn=300,3
G=np.array([[1.,.4,.3],[0,.8,.2],[0,.2,.5]])
# synthetic stage with random shapes: L_i (P,T), D_i (T,P); M_i sums to I
A=np.zeros((n,2,3));D=np.zeros((n,2,3))
z=rng.normal(size=(n,1))*np.r_[np.full(295,.05),np.full(5,3.)][:,None]
A[:,0,0]=rng.normal(size=n);D[:,0]=np.c_[A[:,0,0],rng.normal(size=(n,2))]
A[:,1,1]=rng.normal(size=n);A[:,1,2]=z[:,0];D[:,1,1:]=A[:,1,1:]
gram=np.einsum('ntp,ntq->pq',A,D)/n
M=np.linalg.solve(gram,np.einsum('ntp,ntq->npq',A,D))/n
print('sum M=I',np.abs(M.sum(0)-np.eye(3)).max())
R=isqrt(np.eye(3)-M);print('isqrt',np.abs(R@R@(np.eye(3)-M)-np.eye(3)).max())
Om=np.array([[1.,.5],[.5,2.]]);L=np.linalg.solve(gram,np.moveaxis(A,1,2));V=np.einsum('npt,ts,nqs->npq',L,Om,L)
for c in np.r_[np.eye(3),[[1,1,1.]]]:
    x=np.einsum('npq,p->nq',R,c);Vs=V.sum(0);B=np.zeros((n,n))
    for i in range(n):
        for k in range(n):
            B[i,k]=-x[i]@V[i]@M[k].T@x[k]-x[i]@M[i]@V[k]@x[k]+x[i]@M[i]@Vs@M[k].T@x[k]+(x[i]@V[i]@x[i] if i==k else 0)
    print('bm',bm(c,M,R,V),np.trace(B)**2/np.sum(B*B),'unbiased ratio',np.trace(B)/(c@Vs@c))
