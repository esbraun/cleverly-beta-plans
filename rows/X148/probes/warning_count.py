"""Warnings shown and recorded on the R0 reference workload (point ATE, L0), run from the audit folder."""
import warnings, collections
import cleverly
from harness import data
from harness.learners import learner_set
frame, truth = data.make("point", n=100_000, p=100, outcome="binary")
ls = learner_set("L0", truth=None)
study = cleverly.CausalStudy(frame, design=cleverly.PointTreatment(**truth.design))
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter("always")
    r = study.identify(cleverly.ATE()).estimate(outcome_learner=ls["outcome_classification"], treatment_learner=ls["treatment"], random_state=0)
c = collections.Counter((x.category.__name__, str(x.message)[:90]) for x in w)
for k, v in c.most_common(): print(v, k)
print("recorded:", [(f.category, f.count) for f in r.fit_warnings])
