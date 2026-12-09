"""X151-F5 review R2/R8.6: wall time of one n = 2000 iid_mix6 fit (OMP_NUM_THREADS=1, 4-core box, other
jobs running): in-sample and cross-fitted full-refit bootstrap, and the default SuperLearner."""
import sys, warnings, numpy as np, time
sys.path.insert(0, "/home/user/cleverly-beta-plans/rows/X151/fixes/F1/d2")
import d2, cells as C
from cleverly.estimators import TMLE
c = [x for x in C.build_cells() if x["name"] == "iid_mix6"][0]
d, cov, cl, w = d2.point_draw(c, np.random.default_rng(3))
q, g = d2.learners(); warnings.simplefilter("ignore")
for kw, idk in (({"cross_fit": False, "n_bootstrap": 100}, {}), ({"n_bootstrap": 100}, {}), ({"cross_fit": False, "n_bootstrap": 100}, {"id": "cl"})):
    t=time.time()
    try:
        r = TMLE(outcome_learner=q, treatment_learner=g, random_state=1, estimands=("ate","ey1","ey0","att"), **kw).fit(d, outcome="Y", treatment="A", covariates=cov, **idk).single()
        b = r.bootstrap
        print(kw, idk, round(time.time()-t,2), type(b).__name__, [a for a in dir(b) if not a.startswith("_")][:30])
        e=r["att"]; print(" att se", e.std_error, "ci", e.ci, "label", e.support.label, getattr(e,"bootstrap",None))
    except Exception as ex: print(kw, idk, type(ex).__name__, str(ex)[:300])

for s in (3, 4):
    d, cov, cl, w = d2.point_draw(c, np.random.default_rng(s)); t = time.time()
    r = TMLE(random_state=1, estimands=("ate", "ey1", "ey0", "att")).fit(d, outcome="Y", treatment="A", covariates=cov).single()
    print("default SuperLearner", round(time.time() - t, 1), {e: (r[e].support.label, round(r[e].std_error, 4)) for e in ("ate", "ey1", "att")})
