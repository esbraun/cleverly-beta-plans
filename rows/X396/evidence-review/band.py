"""Critical value of a band on two medians when the added part sits inside the variance."""
import warnings; warnings.filterwarnings("ignore")
import numpy as np
from dataclasses import replace
from reproduce import fit,contrast
from cleverly.inference.multiplier import simultaneous_bands
f,t=fit(5,"point");k,e=contrast(f);P=[r.estimates[k] for r in f.repeats]
other=next(v for n,v in f.estimates.items() if n!=k)
v=np.median([p.variance+p._added+(p.psi-e.psi)**2 for p in P]);z=replace(e,variance=v,skew_interval=True)
for tag,x in (("main",e),("complete variance",z)):
    print(tag,"SE %.5f critical value %.3f"%(x.std_error,simultaneous_bands({k:x,other.name:other},random_state=1).critical_value))
