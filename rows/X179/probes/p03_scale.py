"""X179 p03: learners() default checks at scale with a scalable learner (P2, P25).

Binary-treatment ATE, n rows, p covariates, logistic nuisances. Times each default check alone
with alternatives={"glm": GLM()} (the default library swap is X179-F1), plus plan_only.
Run: python -I p03_scale.py n p
"""

import sys, time, resource, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly import CausalStudy, PointTreatment, ATE
from cleverly.learners import GLM

n = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
p = int(sys.argv[2]) if len(sys.argv) > 2 else 5
rng = np.random.default_rng(7)
w = rng.standard_normal((n, p))
a = (rng.uniform(size=n) < 1 / (1 + np.exp(-(0.5 * w[:, 0] - 0.3 * w[:, 1])))).astype(int)
y = (rng.uniform(size=n) < 1 / (1 + np.exp(-(-0.2 + 0.5 * a + 0.5 * w[:, 1] - 0.2 * w[:, 2])))).astype(float)
cols = [f"W{j}" for j in range(p)]
f = pd.DataFrame(w, columns=cols).assign(A=a, Y=y)
s = CausalStudy(f, design=PointTreatment(outcome="Y", treatment="A", adjustment=cols))
lr = LogisticRegression(max_iter=1000)
rss = lambda: resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
t0 = time.time()
r = s.estimate(ATE(), outcome_learner=lr, treatment_learner=lr, random_state=1)
print(f"n={n} p={p} fit {time.time()-t0:.1f}s rss {rss():.0f} MB", flush=True)
t0 = time.time()
plan = r.diagnostics.learners(plan_only=True)
print(f"plan_only {time.time()-t0:.1f}s: " + "; ".join(f"{c.name}={c.refits}" for c in plan.checks), flush=True)
ALT = {"glm": GLM()}
for check in ("calibration", "overfit_gap", "history", "drift", "swaps"):
    t0 = time.time()
    try:
        out = r.diagnostics.learners(checks=(check,), alternatives=ALT, random_state=0)
        c = [c for c in out.checks if c.name == check][0]
        print(f"{check}: {time.time()-t0:.1f}s refits={c.refits} flagged={c.flagged} rss {rss():.0f} MB", flush=True)
    except Exception as e:
        print(f"{check}: {type(e).__name__}: {str(e)[:200]} after {time.time()-t0:.1f}s", flush=True)
