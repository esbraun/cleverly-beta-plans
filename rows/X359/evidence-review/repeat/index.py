import numpy as np
from scipy.special import expit
from cleverly.estimators.reduced import ReducedSet
from cleverly.fluctuation.reduced import reduced_mechanism_covariate
from cleverly.fluctuation.mechanism import solve_bounded_mechanism
rng=np.random.default_rng(359)
N=1000;lo=5/(np.sqrt(N)*np.log(N));bounds=lo,1-lo
for scale in [np.sqrt(.52),1.,1.5]:
    counts=[];errs=[]
    for i in range(100):
        g=expit(scale*rng.normal(size=N));a=rng.binomial(1,g).astype(float)
        qr=np.zeros((N,2,1));qr[:,1,0]=.2
        obj=ReducedSet(qr,np.full((N,2),.5),0*qr,(0.,1.),bounds)
        h=reduced_mechanism_covariate(obj,g,bounds=bounds)[:,1:]
        sol=solve_bounded_mechanism(a,g,h,np.ones(N),bounds=bounds)
        t=sol.propensity;counts.append([(g<lo).any(),(t<=lo).any()])
        errs.append([abs(np.mean(.2*(a-t)/u)) for u in [t,g,g.clip(*bounds)]])
    print(scale,np.mean(counts,0),np.max(errs,0),np.sum(np.array(errs)>1e-8,0))
