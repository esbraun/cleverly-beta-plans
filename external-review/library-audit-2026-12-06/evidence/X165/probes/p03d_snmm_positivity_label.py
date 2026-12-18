"""X165 p03d: SNMM, node-2 treatment deterministic given A1 = 1, Gaussian outcome, adaptive learners.

Does the fit refuse (min_eigenvalue), warn, and what label does the unidentified coefficient read?
"""
import warnings
import numpy as np, pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
from cleverly.longitudinal import StructuralNestedMean
rng = np.random.default_rng(0); n = 4000
W = rng.normal(size=n); A1 = rng.binomial(1, 1 / (1 + np.exp(-W)))
L2 = W + A1 + rng.normal(size=n)
A2 = np.where(A1 == 1, 1, rng.binomial(1, 1 / (1 + np.exp(-0.5 * L2))))
Y = W + L2 + 1.0 * A1 + (0.5 + 0.7 * A1) * A2 + rng.normal(size=n)  # blip2 = 0.5 + 0.7*A1
f = pd.DataFrame(dict(W=W, A1=A1, L2=L2, A2=A2, Y=Y))
kw = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W"], time_varying=[[], ["L2"]], family="gaussian")
for name, ol, tl in [("HGB", HistGradientBoostingRegressor(max_iter=100, random_state=0), HistGradientBoostingClassifier(max_iter=100, random_state=0))]:
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        try:
            r = StructuralNestedMean({"a": 1, "n": 0}, reference="n", blip_features={1: [], 2: ["A1"]},
                outcome_learner=ol, treatment_learner=tl, n_folds=5, random_state=0).fit(f, **kw)
            print(r.to_frame()[["estimand", "psi", "std_err", "ci_lower", "ci_upper", "support"]].to_string())
            print("eig", r.structural_diagnostics.smallest_eigenvalue, "extreme", r.structural_diagnostics.extreme_share)
            print("reason", r.to_frame()["support_reason"].iloc[0][:300])
        except Exception as e:
            print(name, type(e).__name__, str(e)[:300])
        print("warnings:", [f"{x.category.__name__}: {str(x.message)[:200]}" for x in w])
