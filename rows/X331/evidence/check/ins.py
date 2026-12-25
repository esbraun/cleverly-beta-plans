"""in-sample fit (T57.in_sample), main terms, 2 covariates (6 columns incl. intercept), n 2000"""
import sim,sys,time,numpy as np
from sim import *
def run(sh,c,sec):
    tr=truth(sh,c,"std"); r=[]; k=0; t0=time.time()
    while time.time()-t0<sec:
        rng=np.random.default_rng([55,k,int(c*1000)]); k+=1; n=2000
        x,gg,a,y=draw(rng,n,2,sh,c,"std","std"); q0,q1=learn("main",x,a,y,np.ones((n,1))); q0,q1=q0[:,0],q1[:,0]; at=np.zeros(n,int); size=np.array([n])
        P=[mean_of(z,q0,q1,gg,a,y,at,1,size) for z in (q1>q0,np.zeros(n,bool),np.ones(n,bool))]
        psi=P[0][0]; se=np.sqrt((P[0][1]**2).sum()); sl=1/psi/(1-psi); o=[expit(logit(psi)-Z*se*sl)<tr[0]<expit(logit(psi)+Z*se*sl)]
        for j in (1,2):
            d=psi-P[j][0]; s=np.sqrt(((P[0][1]-P[j][1])**2).sum()); o.append(np.nan if s<1e-9 else abs(d-tr[0]+tr[j])<Z*s)
        r.append(o+[(psi-tr[0])/se])
    r=np.array(r,float); print("in sample",sh,c,len(r),"value %.3f vs none %.3f vs all %.3f bias %.2f"%tuple(np.nanmean(r,0)),flush=True)
for sh,c in (("const",0.),("const",.05),("w1",.05),("const",.15),("w1",.15),("std",1.)): run(sh,c,25)
