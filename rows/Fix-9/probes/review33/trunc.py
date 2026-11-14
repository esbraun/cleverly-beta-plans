"""Review 3.3: does truncation_curve move an MTP fit's estimate on either route?"""
import sys, warnings
sys.path.insert(0, "/tmp/claude-0/fix9-review31/src0/src"); sys.path.insert(0, "/tmp/claude-0/fix9-review31")
import numpy as np, laws
from cleverly.estimators import TMLE
from cleverly.interventions import Shift
from cleverly.sensitivity.positivity import truncation_curve
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
f = laws.draw("G", 1000, 5)
warnings.simplefilter("ignore")
for ratio, lrn in (("classifier", LogisticRegression(max_iter=2000)), ("density", LogisticRegression(max_iter=2000))):
    res = TMLE(policies=(Shift(1.0, cap=None),), outcome_learner=LinearRegression(), treatment_learner=lrn,
               ratio=ratio, cross_fit=False, random_state=0).fit(f, outcome="Y", treatment="A", covariates=["W1", "W2"]).single()
    rn = np.asarray(res.nuisance.policies.policy_ratio[:, 0]); print(ratio, "ratio max", round(rn.max(), 3), "g_bounds", res.estimator.g_bounds)
    try:
        tc = truncation_curve(res, bounds=[0.001, 0.05, 0.2, 0.4])
        cols = [c for c in tc.columns if c in ("estimand", "bound_lower", "lower", "estimate", "psi")]
        print(tc[[c for c in tc.columns if c in ("estimand","lower_bound","g_lower","bound","estimate")]].to_string() if False else tc.iloc[:, :6].to_string())
    except Exception as e:
        print("refused:", type(e).__name__, str(e)[:300])
