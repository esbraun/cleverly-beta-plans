import warnings; warnings.simplefilter("ignore")
import numpy as np, time
from cleverly.msm import MSM
from tests.studies import few_cluster_floor_ltmle as xl
from tests.studies.clustered_crossfit_ltmle import NODES, ID
dur = {"always": 2.0, "never": 0.0, "treat then continue if l2 positive": 1.5}
msm = MSM(design=lambda lab, h, rows: np.column_stack([np.ones(len(rows)), np.full(len(rows), dur[str(lab)]), np.asarray(rows["W1"]), dur[str(lab)]*np.asarray(rows["W1"])]), terms=("1","d","w1","d:w1"), design_kind="known")
t=time.process_time()
for r in range(10):
    s = xl.subject(10, msm=msm, reference=None)
    res = s.fit(xl.draw("equal40", 10, r)[0], outcome="Y", id=ID, **NODES)
print((time.process_time()-t)/10, {k: v.inference for k, v in res.estimates.items()})
