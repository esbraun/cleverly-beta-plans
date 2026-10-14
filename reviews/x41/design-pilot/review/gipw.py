import warnings, sys, time, json; warnings.simplefilter("ignore")
import numpy as np
from joblib import Parallel, delayed
from tests.studies import canonical_sequential_baselines as s
from tests.studies import sequential_baselines_laws as laws
names=s.G_ESTIMANDS
truth=s.g_estimand_truths(laws.G)
def one(r):
    f=laws.G.sample(2000, 9_100_000+r)
    out=[]
    for est in ("hajek","ht"):
        a=s.fit(est,"G",f)
        out.append([[a[n].psi, a[n].std_error] for n in names])
    return out
R=int(sys.argv[1]); t=time.time()
res=np.array(Parallel(n_jobs=4, batch_size=8)(delayed(one)(r) for r in range(R)))
np.save("gipw.npy", res)
print("wall", round(time.time()-t,1))
for i,est in enumerate(("hajek","ht")):
    for j,n in enumerate(names):
        e=res[:,i,j,0]; se=res[:,i,j,1]; tr=truth[n]
        r=se.mean()/e.std(ddof=1)
        sdr=r*np.sqrt(1/(2*(R-1))+ (se.std()/se.mean())**2/R)
        print(est, n, "ratio", round(r,4), "+-", round(sdr,4), "cov", round(float(np.mean(np.abs(e-tr)<=1.959964*se)),4), "bias/sd", round((e.mean()-tr)/e.std(),3))
