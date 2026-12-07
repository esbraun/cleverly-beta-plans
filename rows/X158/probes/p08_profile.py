"""Profile the library overhead of a dose curve fit (L0-like logistic learners)."""
import cProfile, pstats, warnings, sys, time
warnings.simplefilter("ignore")
sys.path.insert(0, "/home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06")
from harness.data import point
from sklearn.linear_model import LogisticRegression
from cleverly.dose_response import DoseResponse
from cleverly.estimators import DoseResponseTMLE
n, p = int(sys.argv[1]), int(sys.argv[2])
frame, truth = point(n=n, p=p, outcome="binary", treatment="continuous", n_truth=1000)
d = truth.design; cov = list(d["adjustment"])
curve = DoseResponse(doses=(-1.0, 0.0, 1.0), bandwidths=(0.5, 1.0), support=(-2.0, 2.0))
e = DoseResponseTMLE(curve, outcome_learner=LogisticRegression(max_iter=200), treatment_learner=LogisticRegression(max_iter=200), random_state=0)
pr = cProfile.Profile(); t = time.time(); pr.enable()
r = e.fit(frame, outcome=d["outcome"], treatment=d["treatment"], covariates=cov)
pr.disable(); print("wall", time.time() - t, "n_nodes", r.n_nodes)
pstats.Stats(pr).sort_stats("cumulative").print_stats(35)
