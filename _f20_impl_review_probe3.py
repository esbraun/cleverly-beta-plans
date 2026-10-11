import warnings
import numpy as np
from sklearn.linear_model import LogisticRegression
import cleverly
from cleverly.estimators import TMLE
from cleverly.inference.results import reported_status
from tests.unit.test_attributable_mar_stack import _frame
assert "cleverly-tmle-beta-f20" in cleverly.__file__
warnings.simplefilter("ignore")
fw = _frame().assign(w=np.linspace(0.5, 1.5, 400))
for est in (("ey0",), ("ey_obs",), ("ey_obs", "ey0", "par")):
    for delta in (True, False):
        frame = fw if delta else fw.assign(Y=fw["Y"].fillna(0.0)).drop(columns="Delta")
        try:
            r = TMLE(outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(),
                     missingness_learner=LogisticRegression(), estimands=est, cross_fit=False).fit(
                frame, outcome="Y", treatment="A", covariates=("W1", "W2"),
                weights="w", weights_estimated=True, **({"delta": "Delta"} if delta else {})).single()
            print(est, delta, reported_status(r.estimates), {k: v.inference for k, v in r.estimates.items()})
        except Exception as exc:
            print(est, delta, type(exc).__name__, exc)
rj = TMLE(outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(),
          missingness_learner=LogisticRegression(), estimands=("ey_obs", "ey0", "ey1", "par"), cross_fit=False).fit(
    _frame(), outcome="Y", treatment="A", covariates=("W1", "W2"), delta="Delta").single()
for row in rj.sensitivity.capabilities:
    if row.operation in ("tipping_gamma",):
        print(row)
