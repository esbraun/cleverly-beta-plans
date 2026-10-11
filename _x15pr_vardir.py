"""Post-run review probe: the projection prediction of the variance-direction ratio.

At a large n, fit the known-mechanism TMLE with the wrong outcome regression and read its ATE
influence curve D.  A maximum-likelihood mechanism in the saturated W2 model has the curve
D - Pi(D | S), with S = (A - g0) * (1, W2).  The predicted estimated-over-declared SD ratio is
sqrt(1 - Var(Pi) / Var(D)).  The parametric fit at the same n gives a direct check.
"""

import numpy as np

import cleverly
from tests.studies import canonical_known_mechanism as study
from tests.studies import known_mechanism_law as law

assert "cleverly-tmle-beta-x15" in cleverly.__file__
n = 1_000_000
frame = law.sample(n, 987654)
known = study.fit_cleverly(frame, outcome="wrong", mechanism="known")
param = study.fit_cleverly(frame, outcome="wrong", mechanism="correct")
d = np.asarray(known.estimates["ate"].influence_curve, dtype=float)
dp = np.asarray(param.estimates["ate"].influence_curve, dtype=float)
a = frame["A"].to_numpy(float)
w2 = frame["W2"].to_numpy(float)
g0 = law.mechanism(w2)[:, 1]
scores = np.column_stack([(a - g0), (a - g0) * w2])
coef, *_ = np.linalg.lstsq(scores, d - d.mean(), rcond=None)
projection = scores @ coef
ratio = np.sqrt(1 - projection.var() / d.var())
print("known IC sd", d.std(), "projected sd", (d - projection).std())
print("predicted estimated/known SD ratio", ratio)
print("parametric-fit reported IC sd", dp.std(), "ratio to known IC sd", dp.std() / d.std())
print("known estimate", known.estimates["ate"].estimate, "param", param.estimates["ate"].estimate)
print("sd at n=2000: known", d.std() / np.sqrt(2000), "projected", (d - projection).std() / np.sqrt(2000))
