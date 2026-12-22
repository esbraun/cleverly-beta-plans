"""Linear-in-errors, exact expectation: one node a, saturated; psi, mu0, level1. psi part gets root+factor; own part untouched."""
import numpy as np
rng=np.random.default_rng(2)
def go(sz,thin=0,rho=.3):
    cl=np.repeat(np.arange(len(sz)),sz);n=len(cl);J=len(sz);a=rng.binomial(1,.5,n)*1.
    if thin: a=np.ones(n);a[rng.choice(n,thin,replace=False)]=0
    z=a-a.mean();G=z@z/n;s=np.bincount(cl)/n;M=np.bincount(cl,z*z)/n/G
    Om=(1-rho)*np.eye(n)+rho*(cl[:,None]==cl[None]);one=np.ones((1,n))/n
    H=np.outer(np.ones(n),z/G/n)            # psi_hat as each row
    b=(z/G/n)[None]                          # psi = b e
    Ycent=np.eye(n)-one                      # y-ybar   (partial out intercept)
    res=Ycent-np.outer(z,b)                  # residual for score
    psi=(z/G)[:,None]*res
    adj=np.eye(n)-np.outer(a,b); mu=np.ones((1,n))/n@adj; own=adj-mu; mz=a.mean()
    f=(1-M)**-.5; g=f*(1-s)*np.sqrt(J/(J-1)); R={}
    Z=np.zeros((J,n));Z[cl,np.arange(n)]=1
    def var(ic):
        S=Z@ic;T=(S-np.outer(s,S.sum(0)))/(1-s)[:,None];return (J-1)/J*np.sum((T@Om)*T)/n**2
    for nm,q in (('shipped',np.ones(J)),('factor',g)):
        p=q[cl][:,None]*psi
        R[nm]=[var(p)/(b@Om@b.T).item(),var(own-mz*p)/(mu@Om@mu.T).item(),var(own-mz*p+p)/((mu+b)@Om@(mu+b).T).item()]
    return {k:np.round(v,3) for k,v in R.items()}
for nm,sz,t in [('20 equal',[20]*20,0),('16x10+4x60',[10]*16+[60]*4,0),('9x10+60',[10]*9+[60],0),('200x5 thin 9',[5]*200,9),('200 uneq thin 9',[3]*180+[23]*20,9)]: print(nm,'[psi,mu0,level1]/truth',go(sz,t))
