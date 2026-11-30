"""Rev 2 check: CPU s per LTMLE fit, known against estimated (GLM) mechanisms, and MSM fits in sample and across counts."""
import warnings, time
warnings.simplefilter("ignore")
import numpy as np
from cleverly.msm import MSM
from cleverly.learners import GLM
from tests.studies import few_cluster_floor_ltmle as xl
from tests.studies.clustered_crossfit_ltmle import NODES, ID
R = 8
def timeit(tag, fn):
    t = time.process_time(); ok = 0
    for r in range(R):
        try: fn(r); ok += 1
        except Exception as e: err = str(e)[:80]
    print(f"{tag:40s} {(time.process_time()-t)/R:.3f} s/fit ok={ok}/{R}", flush=True)
EST = dict(treatment_learner=GLM(family="binomial"), censoring_learner=GLM(family="binomial"))
dur = {"always": 2.0, "never": 0.0, "treat then continue if l2 positive": 1.5}
msm = MSM(design=lambda lab, h, rows: np.column_stack([np.ones(len(rows)), np.full(len(rows), dur[str(lab)]), np.asarray(rows["W1"]), dur[str(lab)]*np.asarray(rows["W1"])]), terms=("1","d","w1","d:w1"), design_kind="known")
for J in (4, 10, 39):
    timeit(f"J{J} xfit known", lambda r: xl.subject(J).fit(xl.draw("equal40", J, r)[0], outcome="Y", id=ID, **NODES))
    timeit(f"J{J} xfit estimated", lambda r: xl.subject(J, **EST).fit(xl.draw("equal40", J, r)[0], outcome="Y", id=ID, **NODES))
    timeit(f"J{J} insample known", lambda r: xl.subject(J, n_folds=1).fit(xl.draw("equal40", J, r)[0], outcome="Y", id=ID, **NODES))
    timeit(f"J{J} insample estimated", lambda r: xl.subject(J, n_folds=1, **EST).fit(xl.draw("equal40", J, r)[0], outcome="Y", id=ID, **NODES))
    timeit(f"J{J} xfit msm known", lambda r: xl.subject(J, msm=msm, reference=None).fit(xl.draw("equal40", J, r)[0], outcome="Y", id=ID, **NODES))
    timeit(f"J{J} insample msm known", lambda r: xl.subject(J, n_folds=1, msm=msm, reference=None).fit(xl.draw("equal40", J, r)[0], outcome="Y", id=ID, **NODES))
