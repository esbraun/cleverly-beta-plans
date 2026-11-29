# Review 4 (plan rev 4), T19's route mutation. T19 says that gating the route on
# cluster_variance alone lets "the repeats=2 fit" run. repeats above 1 needs cross_fit=True
# (crossfit.py _cross_fit_policy_refusal, item 5), and 1.2 refuses replicate_variance='refit'
# with cross_fit=True by its own row, so a refit fit with repeats=2 is refused by that row
# whatever the route gate does. Run from the cleverly-tmle checkout.
import warnings; warnings.filterwarnings("ignore")
from sklearn.linear_model import LogisticRegression, LinearRegression
from cleverly.estimators.tmle import TMLE
try:
    TMLE(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(),
         cross_fit=False, repeats=2)
    print("cross_fit=False, repeats=2 -> constructed")
except Exception as exc:
    print("cross_fit=False, repeats=2 ->", type(exc).__name__, str(exc)[:140])
