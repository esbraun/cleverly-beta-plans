"""Post-run review probe: does density_bins=None reach the growing rule through the package?

Not committed.  Checks fit_conditional_density at n = 2,000 (rule gives 26, old default 20) and
the point TMLE policy fit's density diagnostics.
"""

import sys
import warnings

WT = "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x12"
sys.path[:0] = [WT + "/src", WT]
warnings.simplefilter("ignore")

import numpy as np  # noqa: E402
from sklearn.linear_model import LinearRegression, LogisticRegression  # noqa: E402

import cleverly  # noqa: E402
from cleverly.learners import Folds  # noqa: E402
from cleverly.learners.density import default_density_bins, fit_conditional_density  # noqa: E402

assert cleverly.__file__.replace("\\", "/").startswith(WT), cleverly.__file__
n = 2000
rng = np.random.default_rng(1)
w = rng.standard_normal((n, 1))
a = w[:, 0] + rng.standard_normal(n)
fitted, diag = fit_conditional_density(
    LogisticRegression(max_iter=500), w, a, np.ones(n), Folds.single(n)
)
print("fit_conditional_density n=2000 bins:", fitted.edges.size - 1, "rule:", default_density_bins(n))

import pandas as pd  # noqa: E402

from cleverly import TMLE  # noqa: E402
from cleverly.interventions import Shift  # noqa: E402

y = a + w[:, 0] + rng.standard_normal(n)
frame = pd.DataFrame({"W": w[:, 0], "A": a, "Y": y})
try:
    est = TMLE(
        outcome_learner=LinearRegression(),
        treatment_learner=LogisticRegression(max_iter=500),
        n_folds=1,
    )
    result = est.fit(frame, treatment="A", outcome="Y", covariates=["W"], policies={"up": Shift(0.5)})
    density = getattr(result.nuisance, "density", None)
    print("TMLE density bins:", None if density is None else density.n_bins)
except Exception as error:  # report the signature mismatch rather than guess
    print("TMLE probe skipped:", type(error).__name__, str(error)[:300])
