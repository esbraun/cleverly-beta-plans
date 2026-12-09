"""Labels of one unclustered mix6 fit with and without att (D2 learners, seed 3)."""
import sys, warnings, numpy as np
sys.path.insert(0, "/home/user/cleverly-beta-plans/rows/X151/fixes/F1/d2")
import d2, cells as C
from cleverly.estimators import TMLE
c = [x for x in C.build_cells() if x["name"] == "iid_mix6"][0]
d, cov, cl, w = d2.point_draw(c, np.random.default_rng(3))
q, g = d2.learners(); warnings.simplefilter("ignore")
for est in (("ate","ey1","ey0","att"), ("ate","ey1","ey0")):
    r = TMLE(outcome_learner=q, treatment_learner=g, random_state=1, estimands=est).fit(d, outcome="Y", treatment="A", covariates=cov).single()
    print(est, {e: (r[e].support.label, r[e].support.row) for e in est})
