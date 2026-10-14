import warnings; warnings.simplefilter("ignore")
import numpy as np
from joblib import Parallel, delayed
from tests.studies import canonical_sequential_baselines as s
from tests.studies import sequential_baselines_laws as laws
from tests.studies.evidence.properties import reported_inference
names=s.D2_ESTIMANDS
def one(r):
    f=laws.D2.sample(2000, 555000+r)
    out=[]
    for est in ("hajek","ht"):
        a=s.fit(est,"D2",f); b=s.fit(est,"D2",f,mechanism=s.FixedMechanismGLM())
        out.append([reported_inference(b[n])[0]/a[n].std_error for n in names])
    return out
res=np.array(Parallel(n_jobs=4)(delayed(one)(r) for r in range(40)))
for i,est in enumerate(("hajek","ht")):
    print(est, dict(zip(names, res[:,i,:].mean(0).round(3))))
