import sys, warnings
sys.path.insert(0, "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-f1")
import numpy as np
import cleverly
assert "beta-f1" in cleverly.__file__
from cleverly.msm import MSM
from cleverly.longitudinal.estimator import longitudinal_truncation_curve
from tests.unit import test_pooled_longitudinal_policy_targeting as pooled
from tests.unit import test_longitudinal_policy_msm as m
from tests import discrete_law_longitudinal_multivalue as law
warnings.simplefilter("ignore")
res = pooled._fit()
c = longitudinal_truncation_curve(res, [(1e-8, 1 - 1e-8), 0.1])
print(c[c["estimand"] == "ey_regimen[mix]"][["is_fitted_bound", "delta_from_fitted", "truncated_score_cells"]])
r = m._fit(law.sample(law.PROBS, 900, 7), m._trend(), **m._misspecified(n_folds=5))
c = longitudinal_truncation_curve(r, [(1e-8, 1 - 1e-8), 0.1])
print(c[["estimand", "is_fitted_bound", "delta_from_fitted"]])
