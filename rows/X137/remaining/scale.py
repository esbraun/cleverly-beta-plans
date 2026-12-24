"""closed-form score scale per block against the loop, incl. tiny S and full cells"""
import numpy as np
from cleverly.longitudinal.hazard import _per_survivor as P
r=np.random.default_rng(0)
for J in (1,2):
  for name in ("ordinary","tiny S","full cells"):
    n,T=500,12; lam=r.dirichlet(np.ones(J+1)*.8,size=(n,T))[...,:J]*(.6 if name=="ordinary" else .9999)
    if name=="full cells": k=r.random((n,T))<.1; lam[k]/=lam[k].sum(-1,keepdims=True); none=np.where(k,0.,1-lam.sum(-1))
    else: none=1-lam.sum(-1)
    S=np.cumprod(none,1); bf=np.hstack([np.ones((n,1)),S[:,:-1]]); F=np.cumsum(bf[...,None]*lam,1); inv=1/r.uniform(.01,1,(n,T)); m=np.where(r.random((n,T))<.8,inv,0)
    loop=np.empty((T,n))
    for t in range(1,T+1):
        c=P(F[:,t-1,0][:,None]-F[:,:,0],S); loop[t-1]=np.where(np.arange(T)<t,m*(np.abs(1-c)+(J-1)*np.abs(c)),0).sum(1)
    if J==1: new=S*np.cumsum(P(m,S),1)+np.cumsum(np.where(S>0,0,m),1); nod=S*np.cumsum(P(m,S),1)
    else: new=nod=np.cumsum(m,1)
    print(J,name,"minS",S.min(),"maxrel",np.max(np.abs(new.T-loop)/np.maximum(loop,1e-300)),"mean-rel",np.max(np.abs(new.T.mean(1)-loop.mean(1))/loop.mean(1)),"without dead term",np.max(np.abs(nod.T.mean(1)-loop.mean(1))/loop.mean(1)))
