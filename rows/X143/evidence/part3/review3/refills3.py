import warnings, os, sys, numpy as np
warnings.simplefilter("ignore")
import cleverly.sensitivity.balance as B
from cleverly.sensitivity import covariate_balance
from cleverly.estimators import TMLE
from sklearn.linear_model import LogisticRegression, LinearRegression
from cleverly.datasets import make_binary_outcome, make_multi_arm
count = [0]
orig = B._refill
def counting(columns, rows, centre):
    f = orig(columns, rows, centre)
    def g(out): count[0] += 1; f(out)
    return g
B._refill = counting
lg = lambda: LogisticRegression(max_iter=1000)
fr = make_binary_outcome(n=600, seed=3)[0]
ma = make_multi_arm(n=900, seed=5)[0]
sys.path.insert(0, os.getcwd())
from tests.unit.test_balance_bands_designs import _replicate_fit
cases = {}
for e in ("ate", "att", "atc"):
    cases["2arm-" + e] = TMLE(outcome_learner=lg(), treatment_learner=lg(), n_folds=3, estimands=(e,), random_state=0).fit(fr, outcome="Y", treatment="A").single()
    cases["3arm-" + e] = TMLE(outcome_learner=LinearRegression(), treatment_learner=lg(), q_bounds=(-30.0, 30.0), n_folds=3, estimands=(e,), random_state=0).fit(ma, outcome="Y", treatment="A").single()
cases["replicate"] = _replicate_fit()
for k, r in cases.items():
    count[0] = 0
    t = covariate_balance(r, random_state=1)
    print(k, "refills", count[0], "contrasts", len(t.contrasts), t.reference)
