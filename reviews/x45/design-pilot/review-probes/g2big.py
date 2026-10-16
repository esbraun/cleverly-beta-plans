import sys, warnings, json, time
import numpy as np
from joblib import Parallel, delayed
from tests.studies import canonical_parametric_gformula as s
from tests.studies import parametric_gformula_properties as p
n=int(sys.argv[1]); R=int(sys.argv[2])
names=["ey_regimen[treat_all]","ey_regimen[treat_none]","ate_regimen[treat_all vs treat_none]"]
truth=s.truths("G2")
def one(r):
    warnings.simplefilter("ignore")
    frame=p.draw("G2", n, 777_000_000+r)
    a=s.fit("nice","G2",frame,seed=40_000_000+r,static_only=True)
    return [(a[k].psi,a[k].std_error) for k in names]
t=time.time()
out=np.array(Parallel(n_jobs=2)(delayed(one)(r) for r in range(R)))
np.save(f"{sys.argv[3]}", out)
for j,k in enumerate(names):
    e,se=out[:,j].T; sd=e.std(ddof=1)
    print(k, "bias/sd=%.4f (se %.4f) abs=%.5f ratio=%.4f cov=%.3f"%((e.mean()-truth[k])/sd, 1/np.sqrt(R), e.mean()-truth[k], se.mean()/sd, np.mean(np.abs(e-truth[k])<=1.959964*se)))
print("secs", time.time()-t)
