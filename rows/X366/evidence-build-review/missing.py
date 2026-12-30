"""A fold with weight and no observed outcome under the pooled update and cv_evaluation=True."""
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LinearRegression
import cleverly
from cleverly.estimators import TMLE
from cleverly.learners.crossfit import random_partition
print(cleverly.__file__)
for seed in range(3):
    rng = np.random.default_rng(seed); N = 200; lab = random_partition(N, 5, seed=seed).assignment
    a = rng.integers(2, size=N); x = rng.normal(size=N); D = ((rng.random(N) < .8) & (lab != 2)) * 1
    d = pd.DataFrame({"W": x, "A": a, "Y": np.where(D == 1, 5 + x + a + rng.normal(size=N), np.nan), "D": D, "wt": rng.uniform(.5, 2, N)})
    for scheme in ("pooled", "fold"):
        for t in ("ate", "att"):
            try:
                r = TMLE(outcome_learner=LinearRegression(), treatment_learner=DummyClassifier(), missingness_learner=DummyClassifier(), estimands=(t,), random_state=seed, q_bounds=(-10., 20.), n_folds=5, n_jobs=1, simultaneous=False, cv_evaluation=True, targeting_scheme=scheme).fit(d, outcome="Y", treatment="A", covariates=["W"], weights="wt", delta="D").single()
                e = r.estimates[t]; print(seed, scheme, t, e.psi, e.std_error, e.inference, np.round(r.cv_targeting.fold_estimates[t], 4))
            except Exception as x_: print(seed, scheme, t, type(x_).__name__, str(x_)[:90])
