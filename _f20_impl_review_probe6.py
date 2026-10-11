import warnings
from sklearn.linear_model import LogisticRegression
import cleverly
from cleverly.estimators import TMLE
from tests.unit.test_attributable_mar_stack import _frame
assert "cleverly-tmle-beta-f20" in cleverly.__file__
warnings.simplefilter("ignore")
for est in (("ey_obs", "ey0", "par", "paf"), ("ey0",), ("ey0", "par")):
    r = TMLE(outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(),
             missingness_learner=LogisticRegression(), estimands=est, cross_fit=False).fit(
        _frame(), outcome="Y", treatment="A", covariates=("W1", "W2"), delta="Delta").single()
    for row in r.sensitivity.capabilities:
        if row.operation == "tipping_gamma":
            print(est, row.available, row.status, row.requires_arguments, row.reason)
    try:
        out = r.sensitivity.tipping_gamma()
        print("  bare ->", type(out).__name__)
    except Exception as exc:
        print("  bare ->", type(exc).__name__, str(exc)[:120])
    try:
        out = r.sensitivity.evalue("ey_obs") if "ey_obs" in est else None
        print("  evalue ey_obs", out)
    except Exception as exc:
        print("  evalue ey_obs ->", type(exc).__name__, str(exc)[:160])
