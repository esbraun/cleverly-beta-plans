"""Exact expectation (no simulation) of the reported clustered variance after the plan's factor, V_g=M_g V, one slope; and coverage inputs."""
import numpy as np
from cleverly.inference.cluster import _centring_shares
def E(quad,C): return np.sum(quad*C)
def run(sz,m=None):
    J=len(sz);s=np.asarray(sz)/sum(sz);M=s if m is None else np.asarray(m)/sum(m)
    # S_g indep var M_g (V=1); fitted S^=S-M*sum S
    P=np.eye(J)-np.outer(M,np.ones(J)); C=P@np.diag(M)@P.T
    def var(mult): # (J-1)/J sum((mS - s sum mS)/(1-s))^2
        T=(np.diag(mult)-np.outer(s,mult))/(1-s)[:,None];return (J-1)/J*np.sum((T@C)*T)
    f=(1-M)**-.5
    return var(np.ones(J)),var(f),var(f*(1-s)*np.sqrt(J/(J-1))),np.sum(f*f*np.diag(C))
for nm,sz,m in [('20 equal',[20]*20,None),('16x10+4x60',[10]*16+[60]*4,None),('10: 9x10+1x60',[10]*9+[60],None),('12: 10x10+2x50',[10]*10+[50]*2,None),('5: 4x10+60',[10]*4+[60],None),
  ('200 eq thin 9 clusters',[5]*200,[1]*9+[1e-9]*191),('20 eq, thin 6 clusters 5:1:1:1:1:1',[20]*20,[5,1,1,1,1,1]+[1e-9]*14),('200 eq, same thin',[10]*200,[5,1,1,1,1,1]+[1e-9]*194)]:
    print(nm,'shipped, no factor, with factor, plain sum:',np.round(run(sz,m),4))
