"""X176 probe p06: does the SH registry license the marginal-bound limits at every gamma?

Study SH measured coverage at Gamma = 1.5 only (sentence in validation/_interpretation.py
_sh_rows). Build a fit inside the SH1 scope (Gaussian linear outcome, 20 covariates, n = 8,000,
five-fold TMLE, LinearRegression + LogisticRegression(C=1e6, max_iter=2000)) and read the
limit reading the bounds attach at Gamma = 1.5, 3 and 6.
"""
import warnings
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
import cleverly

warnings.simplefilter("ignore")
rng = np.random.default_rng(0)
n, p = 8000, 20
w = rng.standard_normal((n, p))
a = rng.binomial(1, 1 / (1 + np.exp(-(0.5 * w[:, 0] - 0.3 * w[:, 1]))))
y = a + w[:, :5].sum(1) + rng.standard_normal(n)
cols = [f"W{j}" for j in range(p)]
df = pd.DataFrame(w, columns=cols).assign(A=a, Y=y)
res = cleverly.CausalStudy(df, design=cleverly.PointTreatment(outcome="Y", treatment="A", adjustment=tuple(cols))).estimate(
    cleverly.ATE(), outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(C=1e6, max_iter=2000),
    q_bounds=(float(y.min()) - 1, float(y.max()) + 1), n_folds=5, random_state=0)
for grid in [(1.5,), (1.5, 3.0, 6.0), (6.0,)]:
    b = res.sensitivity.marginal_bounds(gamma=grid)
    r = b.limit_reading
    print(grid, "licensed:", r.licensed, "rung:", r.rung)
print(b.summary())

from cleverly.validation._interpretation import fit_configuration, resolve
fit = fit_configuration(res, "ate")
print(fit)
print(r.sentence)
