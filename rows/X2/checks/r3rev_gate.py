# Review 3 (plan rev 3): _jackknife_configuration_refusal returns None whenever
# cluster_variance != "jackknife" (tmle.py:1665-1666), before any construction check or the
# family table. A replicate_variance="refit" fit keeps cluster_variance="influence_curve" (1.2
# refuses the jackknife beside replicates=), so a measured=False keyword alone would skip every
# construction check. The learner rule is in _jackknife_data_refusal (tmle.py:1703-1745), gated
# the same way, and every text it returns names cluster_variance='jackknife'.
# Run from the cleverly-tmle checkout: python r3rev_gate.py
import warnings; warnings.filterwarnings("ignore")
from sklearn.linear_model import LogisticRegression, LinearRegression
from cleverly.estimators.tmle import TMLE
for kw in ({"cross_fit": True, "repeats": 2}, {"cross_fit": False}):
    base = TMLE(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(), **kw)
    print(kw, "default cluster_variance ->", base._jackknife_configuration_refusal())
    try:
        TMLE(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(),
             cluster_variance="jackknife", **kw)
        print(kw, "jackknife -> constructed")
    except Exception as exc:
        print(kw, "jackknife ->", type(exc).__name__, str(exc)[:110])
