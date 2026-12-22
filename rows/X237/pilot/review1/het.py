# OLS coefficient (the plan's equivalence) with the HC0-type SE, at ratio .02, error variance that depends on W
import numpy as np
for law in("hom-normal","het-sparse","het-normal"):
  for n,p in((1000,19),(4000,79)):
    rng=np.random.default_rng([6,n,len(law)]); e=[];v=[];h=[]
    for i in range(4000 if n==1000 else 800):
        z=rng.normal(size=(n,p)); x=(z>=2.0)*1. if "sparse" in law else z
        a=rng.binomial(1,.5,n); sd=np.sqrt(1+x.sum(1)**2*4) if "het" in law else 1
        X=np.column_stack([np.ones(n),a,x]); y=sd*rng.normal(size=n); b=np.linalg.lstsq(X,y,rcond=None)[0]; r=y-X@b
        s=4*np.mean(r**2)/n; e.append(b[1]); v.append(s); h.append(abs(b[1])<1.96*s**.5)
    print(law,n,p,"SE/SD",round(np.sqrt(np.mean(v))/np.std(e),3),"mcse",round(1/np.sqrt(2*len(e)),3),"cover",round(np.mean(h),3))
