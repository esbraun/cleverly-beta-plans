"""Ten natural learners: the recorded width against the fitted coefficients, and the estimates and limits.

The outcome model is given the learner, the other two are main terms. The coefficient count is that
of the same learner fitted once on the design it receives (treatment and four covariates).
"""
import sys, warnings, pickle, io
warnings.simplefilter("ignore")
import numpy as np
from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import RandomForestClassifier, HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression, LogisticRegressionCV
from sklearn.model_selection import GridSearchCV
from sklearn.pipeline import make_pipeline, Pipeline
from sklearn.preprocessing import PolynomialFeatures, SplineTransformer, StandardScaler, MinMaxScaler
import cleverly
from cleverly.estimators import TMLE
from cleverly.learners import GLM, SuperLearner
from cleverly.sensitivity.missingness import missingness_tilt
from cleverly.validation._interpretation import fit_configuration
from tests.studies import missingness_tilt_law as law
def LR(**k): return LogisticRegression(max_iter=3000, **k)
n = 5000
frame = law.sample(n, 328); rng = np.random.default_rng(7)
for j in (3, 4): frame[f"W{j}"] = rng.normal(size=n)
W = ["W1", "W2", "W3", "W4"]
L = {
 "logistic": LR(), "GLM(interactions=2)": GLM(interactions=2),
 "scaler, logistic": make_pipeline(StandardScaler(), LR()),
 "LogisticRegressionCV (lasso)": LogisticRegressionCV(Cs=3, cv=3, l1_ratios=(1.0,), solver="saga", max_iter=2000, scoring="neg_log_loss", use_legacy_attributes=False),
 "scaler, degree 2, logistic": make_pipeline(StandardScaler(), PolynomialFeatures(2, include_bias=False), LR()),
 "min-max, products only, logistic": make_pipeline(MinMaxScaler(), PolynomialFeatures(2, interaction_only=True, include_bias=False), LR()),
 "cubic splines, logistic": make_pipeline(SplineTransformer(n_knots=5), LR()),
 "random forest": RandomForestClassifier(100, min_samples_leaf=20, random_state=0),
 "boosting": HistGradientBoostingClassifier(max_iter=50, random_state=0),
 "Super Learner: GLM, degree 2, forest": SuperLearner([("g", GLM()), ("p", make_pipeline(PolynomialFeatures(2, include_bias=False), LR())), ("f", RandomForestClassifier(50, min_samples_leaf=20, random_state=0))], n_folds=3),
 "grid search over C": GridSearchCV(LR(), {"C": [.1, 1., 10.]}, cv=3),
}
def coefs(m):
    m = getattr(m, "best_estimator_", m)
    while isinstance(m, Pipeline): m = m.steps[-1][1]
    k = getattr(m, "coef_", None)
    return None if k is None else int(np.size(k))
seen = frame["Delta"].to_numpy() == 1
X = frame[["A", *W]].to_numpy(float)[seen]; y = frame["Y"].to_numpy(float)[seen].astype(int)
for name, learner in L.items():
    r = TMLE(estimands=("ate", "ey1"), outcome_learner=learner, treatment_learner=LR(), missingness_learner=LR(), n_folds=10, random_state=0
        ).fit(frame, outcome="Y", treatment="A", covariates=W, delta="Delta").single()
    from sklearn.base import clone
    k = coefs(clone(learner).fit(X, y))
    c = fit_configuration(r, "ate").fitted_columns
    t = missingness_tilt(r, [1.0]); again = missingness_tilt(pickle.loads(pickle.dumps(r)), [1.0])
    f = t.to_frame() if hasattr(t, "to_frame") else None
    nums = [repr(float(v)) for e in ("ate", "ey1") for v in (r[e].psi, *r[e].confidence_interval())] if hasattr(r["ate"], "confidence_interval") else [repr(float(r[e].psi)) for e in ("ate","ey1")]
    print(f"{name:40s} width {c} coefs {k} licensed {t.descriptive == ()} reload equal {again.readings == t.readings}")
    print("NUM", name, *nums, "" if f is None else f.select_dtypes("number").to_numpy().tolist())
