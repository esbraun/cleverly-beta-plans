import sys,warnings,time; sys.path.insert(0,'.')
import numpy as np
from joblib import Parallel,delayed
from tests.studies import canonical_stochastic_categorical_ltmle as C, stochastic_categorical_ltmle_properties as P
from tests.studies import band_t_reference_properties as B
from tests.studies.evidence.simultaneous import t_band_rows
def one(s,lab=False):
    warnings.simplefilter('ignore')
    f=P.law.sample(P.law.PROBS,2000,700000+s); r=C.fit(f,simultaneous=True)
    names=tuple(r.estimates)
    rows,rec=t_band_rows(r,C.TRUTH,names,label="x",replicate=s,n=2000,requested=1,pointwise_critical=1.959964,constant_cells=(),cells=B.covariate_cells(f))
    return {x["cell"]:x["covered"] for x in rows}|{"df":rec["min_df"],"w":rec["max_relative_widening"]}
if __name__=="__main__":
    R=int(sys.argv[1]);t=time.time()
    o=Parallel(4)(delayed(one)(s) for s in range(R))
    for k in o[0]: print(k,round(float(np.mean([float(x[k]) for x in o])),4), round(float(np.min([float(x[k]) for x in o])),3))
    print(C.ESTIMANDS, time.time()-t)
