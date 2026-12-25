"""Six visits, unpruned trees, few events: largest reported risk per draw. The limit must still stop runaways."""
import sys
from tests.unit.test_outcome_floor_hazard import tree_fit,risks
import numpy as np
out=[]
for c,n,seeds in ((-5.,1000,[836,*range(100,135)]),(-7.,4000,[116,*range(100,110)])):
    for s in seeds:
        r=tree_fit(c,n,s); out.append((max(risks(r)),next(iter(r.fits.values())).hazard.converged))
print("draws",len(out),"largest risk %.3f"%max(x for x,_ in out),"converged",sum(k for _,k in out), "sum %.10f"%sum(x for x,_ in out))
