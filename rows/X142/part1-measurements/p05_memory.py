"""X179 p05: peak memory of each cheap learner check at scale (P25, C5).

Fresh process per call: fit an ATE (n rows, p covariates, logistic nuisances), then run one
call and report the RSS peak above the post-fit peak.
Run: python -I p05_memory.py n p call   (call: plan | calibration | history | nuisance_models)
"""

import sys, time, resource, warnings, json
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly import CausalStudy, PointTreatment, ATE

n, p, call = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
rng = np.random.default_rng(7)
w = rng.standard_normal((n, p))
a = (rng.uniform(size=n) < 1 / (1 + np.exp(-(0.5 * w[:, 0] - 0.3 * w[:, 1])))).astype(int)
y = (rng.uniform(size=n) < 1 / (1 + np.exp(-(-0.2 + 0.5 * a + 0.5 * w[:, 1])))).astype(float)
cols = [f"W{j}" for j in range(p)]
s = CausalStudy(pd.DataFrame(w, columns=cols).assign(A=a, Y=y),
                design=PointTreatment(outcome="Y", treatment="A", adjustment=cols))
lr = LogisticRegression(max_iter=1000)
r = s.estimate(ATE(), outcome_learner=lr, treatment_learner=lr, random_state=1)
rss = lambda: resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
base = rss()
t0 = time.time()
if call == "plan":
    r.diagnostics.learners(plan_only=True)
elif call == "nuisance_models":
    r.diagnostics.nuisance_models()
else:
    r.diagnostics.learners(checks=(call,), random_state=0)
import cleverly
print(json.dumps({"n": n, "p": p, "call": call, "seconds": time.time() - t0, "peak_mb": rss(),
                  "above_fit_mb": rss() - base, "fit_peak_mb": base, "x_mb": n * p * 8 / 2**20,
                  "cleverly": cleverly.__file__}), flush=True)
