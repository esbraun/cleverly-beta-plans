import sys, time, warnings
import numpy as np
sys.path.insert(0, "/home/claude/cleverly-tmle")
from tests import discrete_law_longitudinal_incremental as law
from tests.studies import longitudinal_incremental_common as common
warnings.simplefilter("ignore")
plans = common.constant_plans(law.DELTAS)
for n in (2000, 8000):
    ts = []
    for s in range(4):
        frame = law.sample(law.LAW_A, n, 100 + s)
        t0 = time.process_time(); r = common.fit(frame, law.LAW_A, plans, n_folds=5, reference=law.REFERENCE); ts.append(time.process_time() - t0)
    print(f"IPSI n={n}: cpu s/fit median {np.median(ts):.3f}; names {list(r.estimates)[:6]}", flush=True)
