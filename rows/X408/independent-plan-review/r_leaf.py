"""Leaf of a coefficient under a link: L_c = G^-1 sum_i w_i h_ic D_ic, G = sum w h slope(eta) D D'. Against a finite difference of the projection. Seed 409001."""
import numpy as np
from scipy.optimize import root
g=np.random.default_rng(409001); n=50; D=np.stack([np.ones((n,4)),np.broadcast_to([0,1,2,3.],(n,4)),g.random((n,1))*np.ones((1,4))],2); w=g.uniform(.5,2,(n,1))*g.uniform(.5,2,(1,4)); F=np.array([.3,.45,.7,.9])
for nm,inv,sl in (("logit",lambda e:1/(1+np.exp(-e)),lambda m:m*(1-m)),("log",np.exp,lambda m:m)):
    fit=lambda F:root(lambda b:np.einsum("ic,icp,ic->p",w,D,F-inv(D@b)),[-1.,.1,0],tol=1e-13).x
    b=fit(F); G=np.einsum("ic,icp,icq->pq",w*sl(inv(D@b)),D,D); L=np.linalg.solve(G,np.einsum("ic,icp->pc",w,D))
    N=np.stack([(fit(F+1e-5*e)-fit(F-1e-5*e))/2e-5 for e in np.eye(4)],1); print(nm,"largest gap",abs(L-N).max(),"size",abs(L).max())
