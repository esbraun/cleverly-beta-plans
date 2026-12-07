"""X155 p14: no overlap at all (A = 1(W1 > 0)), default direct point ATE at n = 600: wall time, what
the result reports (psi, SE, support, inference, warnings, representer report flags), against
method="tmle". Truth of the law's ATE is about 0.18.
  $PY rows/X155/probes/p14_separation.py
"""
import time
import warnings

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

from cleverly import ATE, CausalStudy, PointTreatment

r = np.random.default_rng(7)
n = 600
w1, w2 = r.uniform(-1, 1, n), r.uniform(-1, 1, n)
z = r.binomial(1, 0.5, n).astype(float)
a = (w1 > 0).astype(int)
y = r.binomial(1, 1 / (1 + np.exp(-(-0.2 + 0.8 * a + w1 * w2 + 0.3 * z))))
f = pd.DataFrame(dict(Y=y, A=a, W1=w1, W2=w2, Z=z))
e = CausalStudy(f, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "Z"))).identify(ATE())
import sys

methods = [("tmle", {"treatment_learner": LogisticRegression(max_iter=1000)}), ("riesz_tmle", {})]
if len(sys.argv) > 1:
    methods = [m for m in methods if m[0] == sys.argv[1]]
for method, kw in methods:
    t0 = time.perf_counter()
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        res = e.estimate(method, outcome_learner=LogisticRegression(max_iter=1000), random_state=0, **kw)
    print(method, f"wall {time.perf_counter() - t0:.0f}s")
    print(res.to_frame().iloc[0].to_dict())
    for w in caught:
        print("  warn", type(w.message).__name__, str(w.message)[:200])
    if method == "riesz_tmle":
        res.save("/tmp/audit-X155/p14_riesz.cleverly")
        print(res.diagnostics.representer_frame().head(4).to_string()[:1500])
        print(str(res.summary())[:1200])
