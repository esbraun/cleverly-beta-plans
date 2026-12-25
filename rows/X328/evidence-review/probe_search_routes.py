"""The routes on which a search that swaps its model does fit: metadata routing, and a search as a pipeline's last step."""
import warnings
import numpy as np
warnings.simplefilter("ignore")
import sklearn
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import PolynomialFeatures
from cleverly.estimators import TMLE
from cleverly.learners import SuperLearner
from cleverly.sensitivity.missingness import missingness_tilt
from cleverly.validation._interpretation import fit_configuration
from tests.studies import missingness_tilt_law as law

def LR(): return LogisticRegression(max_iter=2000)
def RF(): return RandomForestClassifier(n_estimators=20, min_samples_leaf=20, random_state=0)
def P(d=4): return PolynomialFeatures(d, include_bias=False)
def routed(m): return m.set_fit_request(sample_weight=True)
def grid(est, params): return GridSearchCV(est, params, cv=3, scoring="neg_log_loss")
n = 1000
frame = law.sample(n, 3)
def one(name, make, routing=False):
    with sklearn.config_context(enable_metadata_routing=routing):
        try:
            fit = TMLE(estimands=("ate",), outcome_learner=routed(LR()) if routing else LR(), treatment_learner=routed(LR()) if routing else LR(),
                       missingness_learner=make(), n_folds=10, random_state=0).fit(
                       frame, outcome="Y", treatment="A", covariates=["W1", "W2"], delta="Delta").single()
        except Exception as error:
            print(f"{name:66s} fit fails: {type(error).__name__}: {str(error).strip().splitlines()[-1][:140]}"); return
        c = fit_configuration(fit, "ate").fitted_columns
        ok = missingness_tilt(fit, [1.0]).descriptive == ()
        print(f"{name:66s} width {c}  d2/n {c**2/n:.4f}  cap .0250  licensed {ok}")
def bare():
    from sklearn.pipeline import Pipeline
    return grid(Pipeline([("poly", P()), ("model", routed(RF()))]), {"model": [routed(RF()), routed(LR())]})
one("routing on: poly then model, forest template, [forest, logistic]", bare, True)
one("routing on: review's input", lambda: grid(Pipeline([("model", routed(RF()))]), {"model": [Pipeline([("p", P()), ("m", routed(LR()))])]}), True)
one("routing on: the same, logistic template", lambda: grid(Pipeline([("poly", P()), ("model", routed(LR()))]), {"model": [routed(RF()), routed(LR())]}), True)
one("poly, then a search over a network's activation", lambda: make_pipeline(P(), grid(MLPClassifier((4,), max_iter=200, random_state=0), {"activation": ["identity"]})))
one("poly, then a search over boosting's first model", lambda: make_pipeline(P(), grid(GradientBoostingClassifier(n_estimators=5, max_depth=1), {"init": [LR()]})))
one("search over a Super Learner's library", lambda: grid(SuperLearner([("rf", RF())], n_folds=2), {"library": [[("wide", make_pipeline(P(), LR()))]]}))
try:
    from xgboost import XGBClassifier
    one("poly, then a search over a booster", lambda: make_pipeline(P(), grid(XGBClassifier(n_estimators=5), {"booster": ["gblinear"]})))
except ImportError: print("xgboost absent")
one("SuperLearner with a search candidate (review's input) and a logistic", lambda: SuperLearner([("s", grid(Pipeline([("model", RF())]), {"model": [make_pipeline(P(), LR())]})), ("l", LR())], n_folds=2))
