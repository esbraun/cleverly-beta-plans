"""X155 p12: time a default direct point ATE just inside R-D4 (5 continuous columns, p = 1,025 at
J = 4) at n = 600 and n = 3,000. Prints planned fits, wall time and peak memory.
  $PY rows/X155/probes/p12_wide_default.py N
"""
import resource
import sys
import time
import warnings

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

from cleverly import ATE, CausalStudy, PointTreatment

warnings.simplefilter("ignore")
n = int(sys.argv[1])
r = np.random.default_rng(7)
W = r.uniform(-1, 1, (n, 5))
a = r.binomial(1, 1 / (1 + np.exp(-(0.8 * W[:, 0] - 0.5 * W[:, 1]))))
y = r.binomial(1, 1 / (1 + np.exp(-(-0.2 + 0.8 * a + W[:, 0] * W[:, 1]))))
names = [f"W{i}" for i in range(5)]
frame = pd.DataFrame(W, columns=names).assign(A=a, Y=y)
eff = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=tuple(names))).identify(ATE())
kw = dict(outcome_learner=LogisticRegression(max_iter=1000), random_state=0)
print("planned", eff.planned_fits("riesz_tmle", **kw), flush=True)
t0 = time.perf_counter()
res = eff.estimate("riesz_tmle", **kw)
print(f"wall {time.perf_counter() - t0:.0f}s maxrss {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6:.2f} GB")
print(res.to_frame()[["psi", "std_err", "support"]])
