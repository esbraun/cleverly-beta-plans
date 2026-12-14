"""X151-F5 review R8.3: labels of 20 k = 30, lo = 0.01 fits with and without `id` (does a fit-level
condition already demote the truncation regime?). Seeds default_rng(100 + s)."""
import sys, warnings, numpy as np, collections
sys.path.insert(0, "/home/user/cleverly-beta-plans/rows/X151/fixes/F1/d2")
import d2, cells as C
from cleverly.estimators import TMLE
C.MIX30 = (30, 0.9, 0.01)
c = [x for x in C.build_cells() if x["name"] == "iid_mix30"][0]
warnings.simplefilter("ignore"); cnt = collections.Counter()
for s in range(20):
    d, cov, cl, w = d2.point_draw(c, np.random.default_rng(100 + s))
    for idk in ({}, {"id": "cl"}):
        q, g = d2.learners()
        r = TMLE(outcome_learner=q, treatment_learner=g, random_state=s, estimands=("ate","ey1","ey0")).fit(d, outcome="Y", treatment="A", covariates=cov, **idk).single()
        for e in ("ate","ey1","ey0"): cnt[(bool(idk), e, str(r[e].support.label), str(r[e].support.row))] += 1
for k, v in sorted(cnt.items()): print(k, v)
