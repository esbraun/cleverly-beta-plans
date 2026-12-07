"""X178 probe 17: the near-constant outcome of p10 fails its score check for a real reason (the fluctuation stopped on separation_suspected)."""
import warnings; warnings.simplefilter("ignore")
import numpy as np
from sklearn.linear_model import LogisticRegression
from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.datasets import make_linear_ate
from cleverly.validation import score_check
f, _ = make_linear_ate(n=1500, seed=4); f["Y"] = 0; f.loc[f.index[:3], "Y"] = 1
r = CausalStudy(f, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1","W2","W3","W4"))).identify(ATE()).estimate(outcome_learner=LogisticRegression(max_iter=2000), treatment_learner=LogisticRegression(max_iter=2000), random_state=0)
for row in score_check(r).rows: print(row.name, row.kind, row.score, row.threshold, row.passed, row.converged, row.failure, row.n_iter)
print(r.repeats[0].nuisance.scaler.range, r.estimates["ate"].psi, r.estimates["ate"].plugin_std_error)
