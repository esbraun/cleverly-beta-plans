import sys,warnings,time;warnings.filterwarnings("ignore");sys.path.insert(0,".")
import numpy as np
from scipy.special import expit
from tests.studies.interval_laws import *
z,w=np.polynomial.hermite_e.hermegauss(80);w=w/w.sum()
m=lambda x:expit(.5*x-1)
def truth(l):
    if l in THIN:
        n,s,p,b,r,k=THIN[l];return s*r+(1-s)*b
    if l=="cancel": return float(np.array([50,12000,8000])@[.5,.8,.095]/20050)
    if l in BLIND: n,s,p,a,b=BLIND[l];return s*a+(1-s)*b
    if l=="sound":return .5
    if l in("small","mean","poor"):return float(w@m(z))
    return 1. if l=="rr" else 0.
for l in sys.argv[2:]:
    t0=time.time();c=s=f=0;R=int(sys.argv[1])
    for i in range(R):
        r=np.random.default_rng([99,i])
        fit,nm=fit_law(l,r,i);e=fit[nm]
        if e.supplies_inference:s+=1;c+=e.ci[0]<=truth(l)<=e.ci[1]
    print(l,"truth",round(truth(l),4),"shown",s,"/",R,"cov",round(c/s,3),round(time.time()-t0),"s",flush=True)
