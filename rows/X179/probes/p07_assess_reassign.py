"""X179 p07: assess() leaves learner checks unrun (P10); reassignment scope (P11, P6 refusals).

Run: python -I p07_assess_reassign.py
"""

import os, sys, time, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression, LinearRegression
from cleverly import CausalStudy, PointTreatment, ATE

rng = np.random.default_rng(3)
n = 600
w = rng.standard_normal((n, 2))
a = (rng.uniform(size=n) < 1 / (1 + np.exp(-0.4 * w[:, 0]))).astype(int)
y = (rng.uniform(size=n) < 1 / (1 + np.exp(-(-0.2 + 0.5 * a + 0.5 * w[:, 1])))).astype(float)
f = pd.DataFrame({"W1": w[:, 0], "W2": w[:, 1], "A": a, "Y": y})
s = CausalStudy(f, design=PointTreatment(outcome="Y", treatment="A", adjustment=["W1", "W2"]))
lr = LogisticRegression(max_iter=1000)
r = s.estimate(ATE(), outcome_learner=lr, treatment_learner=lr, random_state=1)

t0 = time.time()
rep = r.assess()
print(f"assess {time.time()-t0:.1f}s; type {type(rep).__name__}")
text = str(rep.summary()) if hasattr(rep, "summary") else str(rep)
for line in text.splitlines():
    if any(k in line.lower() for k in ("learner", "drift", "swap", "overfit", "unrun", "not run", "learners(")):
        print("  assess:", line[:200])

plan = r.diagnostics.learners(checks=("reassignment",), plan_only=True)
c = plan.checks[0]
print(f"reassignment plan: status={c.status} refits={c.refits} | {c.reading[:300]}")

# in-sample fit: verdict scope is cross-fitted ATE only
r2 = s.estimate(ATE(), outcome_learner=lr, treatment_learner=lr, cross_fit=False, random_state=1)
c2 = r2.diagnostics.learners(checks=("reassignment",), plan_only=True).checks[0]
print(f"reassignment plan in-sample: status={c2.status} refits={c2.refits} | {c2.reading[:300]}")

# non-TMLE redirection (P6)
for method in ("aipw", "ipw", "gcomp"):
    try:
        r3 = s.estimate(ATE(), method=method, outcome_learner=lr, treatment_learner=lr, random_state=1)
    except Exception as e:
        print(f"{method}: fit {type(e).__name__}: {str(e)[:150]}")
        continue
    try:
        out = r3.diagnostics.learners(plan_only=True)
        print(f"{method}: learners() NOT refused: {[c.name for c in out.checks]}")
    except Exception as e:
        print(f"{method}: {type(e).__name__}: {str(e)[:250]}")
