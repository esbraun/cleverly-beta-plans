"""A learner changed after the fit: what the result reads, in both directions, and after a reload."""
import pickle, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
from cleverly.estimators import TMLE
import cleverly
from cleverly.sensitivity import omitted_variable as ov
from cleverly.sensitivity.missingness import missingness_tilt
from cleverly.validation._interpretation import fit_configuration
from tests.studies import missingness_tilt_law as law
frame = law.sample(5000, 328)
def LR(): return LogisticRegression(max_iter=2000)
def fit(out, **k):
    e = TMLE(estimands=("ate",), outcome_learner=out, treatment_learner=LR(), missingness_learner=LR(), n_folds=10, random_state=0, **k)
    return e, e.fit(frame, outcome="Y", treatment="A", covariates=["W1", "W2"], delta="Delta").single()
def show(tag, r):
    c = fit_configuration(r, "ate"); t = missingness_tilt(r, [1.0])
    print(f"{tag:52s} width {c.fitted_columns} d2/n {c.fitted_columns**2/5000:.4f} cap .0250 licensed {t.descriptive == ()} psi {r['ate'].psi:.10f} label {r['ate'].support.label} adaptive {c.in_sample_adaptive}")
for a, b in ((4, 1), (1, 4)):
    pipe = make_pipeline(PolynomialFeatures(a, include_bias=False), LR())
    e, r = fit(pipe)
    print("same estimator object", r.estimator is e, "same learner object", r.estimator.outcome_learner is pipe)
    show(f"degree {a}, as fitted", r)
    blob = pickle.dumps(r)
    pipe.set_params(polynomialfeatures__degree=b)
    r.assessment_cache.clear()
    show(f"  then set_params(degree={b})", r)
    show("  saved after the change, reloaded", pickle.loads(pickle.dumps(r)))
    show("  saved before the change, reloaded", pickle.loads(blob))
# the loop a person writes to compare degrees with one pipeline
pipe = make_pipeline(PolynomialFeatures(1, include_bias=False), LR()); kept = []
for d in (4, 2, 1):
    pipe.set_params(polynomialfeatures__degree=d); kept.append((d, fit(pipe)[1]))
for d, r in kept: show(f"loop over one pipeline, fitted at degree {d}", r)
# reassigning the attribute of the estimator
e, r = fit(make_pipeline(PolynomialFeatures(4, include_bias=False), LR())); e.outcome_learner = LR()
show("degree 4, then estimator.outcome_learner = main terms", r)
# what a refit through the result does: the same live reference
r2 = r.estimator.refit(r.data, random_state=0); r2 = r2.single() if hasattr(r2, "single") else r2
print("refit through the result after the change: psi", f"{r2['ate'].psi:.10f}", "against the fit's", f"{r['ate'].psi:.10f}")
