import warnings
import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression
import cleverly
from cleverly.estimators import TMLE
from tests.unit.test_attributable_mar_stack import _frame
assert "cleverly-tmle-beta-f20" in cleverly.__file__
warnings.simplefilter("ignore")
f = _frame()
f["Y"] = np.where(f["Delta"] == 1, np.clip(0.5 + 0.1 * f["W1"], 0.01, 0.99), np.nan)
for est in (("ate", "att"), ("par",), ("ey_obs", "ey0")):
    try:
        TMLE(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(),
             missingness_learner=LogisticRegression(), estimands=est, cross_fit=True, n_folds=5,
             stratify_folds="none", q_bounds=(0.0, 1.0)).fit(f, outcome="Y", treatment="A", covariates=("W1", "W2"), delta="Delta")
        print(est, "OK")
    except Exception as exc:
        print(est, type(exc).__name__, str(exc)[-260:])
