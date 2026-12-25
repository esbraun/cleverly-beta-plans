"""The treatment model of a fit that declares its covariates: its real design, the count, and the reading.

A recording learner writes down the number of input columns that each model receives.
"""
import warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
from cleverly.estimators import TMLE
from cleverly.sensitivity import omitted_variable as ov
from cleverly.sensitivity.missingness import missingness_tilt
from cleverly.validation._interpretation import fit_configuration
from tests.studies import missingness_tilt_law as law
SEEN = {}
real = PolynomialFeatures.fit
def spy(self, X, y=None):
    if len(X) > 100: SEEN.setdefault(self.degree, set()).add(X.shape[1])
    return real(self, X, y)
PolynomialFeatures.fit = spy
def LR(): return LogisticRegression(max_iter=2000)
n = 5000
frame = law.sample(n, 328)
rng = np.random.default_rng(1)
for j in (3, 4): frame[f"W{j}"] = rng.normal(size=n)
for names in (None, ["W1", "W2"], ["W1"], []):
    SEEN.clear()
    kw = {} if names is None else {"treatment_covariates": names}
    try:
        r = TMLE(estimands=("ate",), outcome_learner=LR(), missingness_learner=LR(), n_folds=10, random_state=0,
             treatment_learner=make_pipeline(PolynomialFeatures(2, include_bias=False), LR())).fit(
             frame, outcome="Y", treatment="A", covariates=["W1", "W2", "W3", "W4"], delta="Delta", **kw).single()
    except Exception as e:
        print(names, "fails", type(e).__name__, str(e)[:200]); continue
    c = fit_configuration(r, "ate"); t = missingness_tilt(r, [1.0])
    p = max(SEEN[2]); built = (p + 1) * (p + 2) // 2 - 1 if names != [] else 0
    print(f"treatment_covariates={names}: model gets {p} inputs, builds {built}; recorded width {c.fitted_columns}, d2/n {c.fitted_columns**2/n:.4f} (true {max(4,built)**2/n:.4f}), cap .0250, licensed {t.descriptive == ()}")
    print("   ", t.studied and t.studied[0][1].crowding, "| procedure", c.procedure)
# plain bound rows of X326: does the same restriction reach them?
PolynomialFeatures.fit = real
