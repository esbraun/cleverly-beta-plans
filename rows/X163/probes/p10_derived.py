"""X163 probe 10: ratio / contrast identities, g_bounds binding, swap symmetry."""
import warnings; warnings.simplefilter("ignore")
import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.datasets import make_longitudinal
from cleverly.longitudinal import LTMLE
frame, truth = make_longitudinal(n=2000, seed=4)
kw = dict(outcome_learner=LogisticRegression(max_iter=1000), pseudo_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000), censoring_learner=LogisticRegression(max_iter=1000))
spec = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"], time_varying=[[], ["L2"]], censoring=["C1", "C2"])
r = LTMLE({"always": 1, "never": 0}, reference="never", n_folds=3, random_state=0, **kw).fit(frame, **spec)
a, b, d = r["ey_regimen[always]"], r["ey_regimen[never]"], r["ate_regimen[always vs never]"]
c = r.contrast(lambda x: x[0] - x[1], ["ey_regimen[always]", "ey_regimen[never]"], name="diff")
print("contrast diff vs ate: psi", c.psi - d.psi, "se", c.std_error - d.std_error, "ci", c.ci, d.ci)
rr = r.ratio("ey_regimen[always]", "ey_regimen[never]")
print("rr", rr.psi, a.psi / b.psi, rr.ci, "point in ci", rr.ci[0] <= rr.psi <= rr.ci[1])
orr = r.ratio("ey_regimen[always]", "ey_regimen[never]", kind="or")
print("or", orr.psi, (a.psi/(1-a.psi))/(b.psi/(1-b.psi)), orr.ci)
inv = r.ratio("ey_regimen[never]", "ey_regimen[always]")
print("rr inverse", inv.psi * rr.psi, inv.ci[0] * rr.ci[1], inv.ci[1] * rr.ci[0])
r2 = LTMLE({"always": 1, "never": 0}, reference="always", n_folds=3, random_state=0, **kw).fit(frame, **spec)
print("swap ate", r2["ate_regimen[never vs always]"].psi + d.psi, r2["ate_regimen[never vs always]"].ci, d.ci)
for gb in [(0.01, 1.0), (0.05, 1.0), (0.1, 1.0), (0.2, 1.0)]:
    x = LTMLE({"always": 1, "never": 0}, reference="never", n_folds=3, random_state=0, g_bounds=gb, **kw).fit(frame, **spec)
    m = x.mechanism
    print("g_bounds", gb, x["ate_regimen[always vs never]"].psi, x["ate_regimen[always vs never]"].support.label)
