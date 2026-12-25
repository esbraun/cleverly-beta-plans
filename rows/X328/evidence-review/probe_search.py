"""Which searches hide a wide linear model from the column count. Public API fits.

Run with PYTHONPATH=<library>/src:<library>. Prints the recorded width, the model that won,
its number of coefficients, the cap in columns and whether the reading is licensed.
"""
import sys, warnings
import numpy as np, pandas as pd
warnings.simplefilter("ignore")
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV, RandomizedSearchCV
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler
from cleverly.estimators import TMLE
from cleverly.sensitivity.missingness import missingness_tilt
from cleverly.validation._interpretation import fit_configuration
from tests.studies import missingness_tilt_law as law

LR = lambda: LogisticRegression(max_iter=2000)
RF = lambda: RandomForestClassifier(n_estimators=20, min_samples_leaf=20, random_state=0)
P = lambda d=4: PolynomialFeatures(d, include_bias=False)
won = []

class Seen(GridSearchCV):
    pass

def grid(est, params):
    return GridSearchCV(est, params, cv=3, scoring="neg_log_loss")

SEARCH = {
    "review: forest template, one polynomial candidate": lambda: grid(Pipeline([("model", RF())]), {"model": [make_pipeline(P(), LR())]}),
    "list, forest first in template": lambda: grid(Pipeline([("model", RF())]), {"model": [RF(), make_pipeline(P(), LR())]}),
    "list, logistic template": lambda: grid(Pipeline([("model", LR())]), {"model": [RF(), make_pipeline(P(), LR())]}),
    "poly then model, forest template": lambda: grid(Pipeline([("poly", P()), ("model", RF())]), {"model": [RF(), LR()]}),
    "poly then model, logistic template": lambda: grid(Pipeline([("poly", P()), ("model", LR())]), {"model": [RF(), LR()]}),
    "random search, forest template": lambda: RandomizedSearchCV(Pipeline([("poly", P()), ("model", RF())]), {"model": [RF(), LR()]}, n_iter=2, cv=3, scoring="neg_log_loss", random_state=0),
    "network, activation searched behind poly": lambda: grid(Pipeline([("poly", P()), ("model", MLPClassifier((4,), max_iter=300, random_state=0))]), {"model__activation": ["identity", "relu"]}),
    "control: forest, its own settings": lambda: grid(RF(), {"min_samples_leaf": [10, 30]}),
    "control: poly, forest, its own settings": lambda: grid(Pipeline([("poly", P(2)), ("model", RF())]), {"model__min_samples_leaf": [10, 30]}),
    "control: the wide pipeline alone": lambda: make_pipeline(P(), LR()),
}
n = 1000
frame = law.sample(n, 3)
def one(name, make):
    learner = make()
    fit = TMLE(estimands=("ate",), outcome_learner=LR(), treatment_learner=LR(), missingness_learner=learner,
               n_folds=10, random_state=0).fit(frame, outcome="Y", treatment="A", covariates=["W1", "W2"], delta="Delta").single()
    c = fit_configuration(fit, "ate")
    t = missingness_tilt(fit, [1.0])
    # the same design, fitted once, to see which model wins and how many coefficients it has
    X = frame[["A", "W1", "W2"]].to_numpy(float)
    m = make().fit(X, frame["Delta"].to_numpy(int)); m = getattr(m, "best_estimator_", m)
    last = m
    while isinstance(last, Pipeline): last = last.steps[-1][1]
    k = getattr(last, "coef_", None)
    cols = getattr(c, "fitted_columns", None)
    print(f"{name:52s} width {cols}  won {type(last).__name__} coefs {None if k is None else np.size(k)}  "
          f"d2/n {((cols or 0)**2/n):.4f} cap .0250  licensed {t.descriptive == ()}  psi {fit['ate'].psi:.12f} se {fit['ate'].se if hasattr(fit['ate'],'se') else fit['ate'].std_error}")

for name, make in SEARCH.items():
    try:
        one(name, make)
    except Exception as error:
        print(f"{name:52s} fit fails: {type(error).__name__}: {str(error).strip().splitlines()[-1][:170]}")
