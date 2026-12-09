"""X165 p04b: BlipProjection under the p03d positivity violation (A2 = 1 whenever A1 = 1)."""
import warnings
import numpy as np, pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from cleverly.learners import GLM
from cleverly.longitudinal import BlipProjection
rng = np.random.default_rng(0); n = 4000
W = rng.normal(size=n); A1 = rng.binomial(1, 1 / (1 + np.exp(-W)))
L2 = rng.binomial(1, 1 / (1 + np.exp(-(W + A1)))).astype(float)
A2 = np.where(A1 == 1, 1, rng.binomial(1, 1 / (1 + np.exp(-0.5 * L2))))
Y = rng.binomial(1, 1 / (1 + np.exp(-(0.3 * W + 0.5 * L2 + 0.5 * A1 + (0.4 + 0.5 * A1) * A2 - 1))))
f = pd.DataFrame(dict(W=W, A1=A1, L2=L2, A2=A2, Y=Y))
kw = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W"], time_varying=[[], ["L2"]])
for tl in [HistGradientBoostingClassifier(max_iter=100, random_state=0), GLM(family="binomial")]:
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        try:
            r = BlipProjection(features={1: [], 2: ["A1"]}, outcome_learner=HistGradientBoostingClassifier(max_iter=100, random_state=0),
                pseudo_learner=GLM(), treatment_learner=tl, n_folds=5, random_state=0).fit(f, **kw)
            print(type(tl).__name__, r.to_frame()[["estimand", "psi", "std_err", "support"]].to_string())
        except Exception as e:
            print(type(tl).__name__, type(e).__name__, str(e)[:300])
        print("warnings:", sorted({f"{x.category.__name__}: {str(x.message)[:220]}" for x in w}))
