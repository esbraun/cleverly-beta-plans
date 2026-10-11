import warnings
import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression
import cleverly
from cleverly.estimators import TMLE
from tests.unit.test_attributable_mar_stack import _frame
assert "cleverly-tmle-beta-f20" in cleverly.__file__
warnings.simplefilter("ignore")
f = _frame()
rng = np.random.default_rng(5)
f["Y"] = np.where(f["Delta"] == 1, 3.0 + 2.0 * f["A"] + f["W1"] + rng.normal(size=len(f)), np.nan)
for qb in ((-5.0, 12.0), (-20.0, 30.0)):
    r = TMLE(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(),
             missingness_learner=LogisticRegression(), estimands=("ey_obs", "ey0", "par"), cross_fit=False,
             q_bounds=qb).fit(f, outcome="Y", treatment="A", covariates=("W1", "W2"), delta="Delta").single()
    s = TMLE(outcome_learner=LinearRegression(), missingness_learner=LogisticRegression(), estimands=("ey_obs",),
             cross_fit=False, q_bounds=qb).fit(f, outcome="Y", treatment="A", covariates=("W1", "W2"), delta="Delta").single()
    print(qb, r.psi("ey_obs"), s.psi("ey_obs"), r.psi("ey0"), r.psi("par"), r.psi("ey_obs") - r.psi("ey0"),
          np.allclose(r["par"].influence_curve, np.asarray(r["ey_obs"].influence_curve) - np.asarray(r["ey0"].influence_curve)))
