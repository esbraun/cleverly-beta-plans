"""Emulates the plan: estimates read the corrected curve; _solve and psi_curve stay pure."""
import numpy as np
from dataclasses import replace
from cleverly.longitudinal import structural as S
_old=S.StructuralNestedMean._estimates
def isq(B):
    Y=B.copy();Z=np.broadcast_to(np.eye(B.shape[-1]),B.shape).copy()
    for _ in range(40):Y,Z=.5*(Y+np.linalg.inv(Z)),.5*(Z+np.linalg.inv(Y))
    return Z
def _est(self,data,nodes,regimens,reference,stage,sol,status,classification=None):
    w=sol.weights;n=len(w);T=len(stage.y_res);off=stage.offsets;P=off[-1]
    A=np.zeros((n,T,P));D=np.zeros((n,T,P))
    for t in range(1,T+1):
        A[:,t-1,off[t-1]:off[t]]=w[:,None]*stage.z_res[(t,t)]
        for j in range(t,T+1): D[:,t-1,off[j-1]:off[j]]=stage.z_res[(t,j)]
    M=np.linalg.solve(sol.gram,np.einsum('ntp,ntq->npq',A,D))/n
    if data.cluster is not None:
        u,inv=np.unique(np.asarray(data.cluster),return_inverse=True);G=np.zeros((len(u),P,P));np.add.at(G,inv,M);M=G[inv]
    ic=np.einsum('npq,nq->np',isq(np.eye(P)-M),sol.psi_curve);ic[sol.psi_curve==0]=0
    mu,mc=S._reference_curve(stage,sol.psi,w,ic)
    return _old(self,data,nodes,regimens,reference,stage,replace(sol,psi_curve=ic,mu0=mu,mu0_curve=mc),status,classification)
S.StructuralNestedMean._estimates=_est
