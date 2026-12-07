"""X176 probe p11: tipping_gamma on a ratio uses null_hypothesis=0.0 by default, which a ratio
never reaches, so it reports "no crossing" (None) where the ratio does cross its null of 1.

Same law as p10. The direction arm_gamma={1: -1, 0: 1} lowers arm 1 and raises arm 0, so the
risk ratio falls through 1 inside the default search (-8, 8).
"""
import warnings
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
from cleverly.sensitivity import missingness_tilt, tipping_gamma

warnings.simplefilter("ignore")
ex = lambda x: 1 / (1 + np.exp(-x))
rng = np.random.default_rng(3)
n = 3000
w = rng.standard_normal((n, 2))
a = rng.binomial(1, ex(0.5 * w[:, 0]))
y = rng.binomial(1, ex(-0.5 + 0.6 * a + 0.5 * w[:, 1])).astype(float)
r = rng.binomial(1, ex(1.0 + 0.4 * w[:, 0]))
df = pd.DataFrame({"W1": w[:, 0], "W2": w[:, 1], "A": a, "Y": np.where(r == 1, y, np.nan), "R": r})
fit = TMLE(outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(),
           missingness_learner=LogisticRegression(), random_state=0, estimands=("ate", "rr")).fit(
    df, outcome="Y", treatment="A", covariates=["W1", "W2"], delta="R").single()
d = {1: -1.0, 0: 1.0}
f = missingness_tilt(fit, gamma=(0.0, 1.0, 2.0, 4.0), estimands=["rr", "ate"], arm_gamma=d).to_frame()
print(f[["gamma", "estimand", "psi"]].to_string())
print("tipping ate (null 0 default):", tipping_gamma(fit, estimand="ate", arm_gamma=d))
print("tipping rr  (null default 0.0):", tipping_gamma(fit, estimand="rr", arm_gamma=d))
print("tipping rr  (null_hypothesis=1):", tipping_gamma(fit, estimand="rr", null_hypothesis=1.0, arm_gamma=d))
print("tipping rr use_ci (null default):", tipping_gamma(fit, estimand="rr", use_ci=True, arm_gamma=d))
print("tipping rr use_ci (null 1):", tipping_gamma(fit, estimand="rr", use_ci=True, null_hypothesis=1.0, arm_gamma=d))
print("facade tipping rr:", fit.sensitivity.tipping_gamma(estimand="rr", arm_gamma=d))
