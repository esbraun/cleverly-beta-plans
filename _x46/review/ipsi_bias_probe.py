"""X46 review: single-draw IPSI standardized bias on law I (LAW_A) at the plan's n = 2,000, 5 folds."""
import sys
import time
import warnings

import numpy as np

sys.path.insert(0, "/home/claude/cleverly-tmle")
from tests import discrete_law_longitudinal_incremental as law  # noqa: E402
from tests.studies import longitudinal_incremental_common as common  # noqa: E402

warnings.simplefilter("ignore")
plans = common.constant_plans(law.DELTAS)
reps = int(sys.argv[1]) if len(sys.argv) > 1 else 200
n = int(sys.argv[2]) if len(sys.argv) > 2 else 2000
t0 = time.time()
rows = []
names = None
for s in range(reps):
    frame = law.sample(law.LAW_A, n, 50_000 + s)
    r = common.fit(frame, law.LAW_A, plans, n_folds=5, reference=law.REFERENCE)
    names = list(r.estimates)
    rows.append([(r[k].psi, r[k].std_error) for k in names])
arr = np.asarray(rows)
for j, name in enumerate(names):
    truth = common.truth(law.LAW_A, plans, name)
    est, se = arr[:, j, 0], arr[:, j, 1]
    sd = est.std(ddof=1)
    bias = est.mean() - truth
    cover = np.mean(np.abs(est - truth) <= 1.96 * se)
    print(f"{name}: truth {truth:.4f} bias/sd {bias / sd:+.3f} (mc se {1 / np.sqrt(reps):.3f}) "
          f"se_ratio {se.mean() / sd:.3f} coverage {cover:.3f}", flush=True)
print(f"reps {reps} n {n} wall {time.time() - t0:.0f}s")
