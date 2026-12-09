"""X179 p08: density and ratio_balance checks at scale (P23, P24, C5).

Continuous dose A = 0.5 W0 - 0.3 W1 + N(0, 1), binary Y logistic in (A, W0, W1), p covariates,
logistic nuisances, MTP Shift(0.5) on the density route with density_bins=40 (the default bin count is refused by the memory guard at 100k x 100). Times the fit and each check, with the
peak RSS above the fit.
Run: python -I p08_density_scale.py n p
"""

import sys, time, resource, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly import CausalStudy, PointTreatment, ModifiedTreatmentPolicy as MTP
from cleverly.interventions import Shift

n, p = int(sys.argv[1]), int(sys.argv[2])
rng = np.random.default_rng(5)
w = rng.standard_normal((n, p))
a = 0.5 * w[:, 0] - 0.3 * w[:, 1] + rng.standard_normal(n)
y = (rng.uniform(size=n) < 1 / (1 + np.exp(-(-0.2 + 0.4 * a + 0.5 * w[:, 0] - 0.4 * w[:, 1])))).astype(float)
cols = [f"W{j}" for j in range(p)]
s = CausalStudy(pd.DataFrame(w, columns=cols).assign(A=a, Y=y),
                design=PointTreatment(outcome="Y", treatment="A", adjustment=cols, treatment_kind="continuous"))
rss = lambda: resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
lr = LogisticRegression(max_iter=1000)
t0 = time.time()
r = s.estimate(MTP([Shift(0.5, cap=None)]), outcome_learner=lr, treatment_learner=lr, ratio="density", density_bins=40, random_state=2)
base = rss()
print(f"n={n} p={p} density-route fit {time.time()-t0:.1f}s rss {base:.0f} MB", flush=True)
for check in ("density", "ratio_balance"):
    t0 = time.time()
    out = r.diagnostics.learners(checks=(check,), random_state=0)
    c = [c for c in out.checks if c.name == check][0]
    print(f"{check}: {time.time()-t0:.1f}s status={c.status} flagged={c.flagged} peak RSS {rss():.0f} MB (+{rss()-base:.0f})", flush=True)
