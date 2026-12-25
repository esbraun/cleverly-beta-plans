"""The same two holes on the rows of X326 (a bound with no feature): 10 covariates, 2,000 rows, 5 folds.

Treatment model: products of 10 covariates, 65 columns, where the cap allows 10.
"""
import warnings
warnings.simplefilter("ignore")
import sklearn
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import PolynomialFeatures
from cleverly.estimators import TMLE
from cleverly.sensitivity import omitted_variable as ov
from cleverly.validation._interpretation import fit_configuration
from tests.studies import ovb_limit_plain as study
cell = next(iter(study.CELLS))
fit0 = study.fit(cell, study.draw(cell, study.CELLS[cell].n, 11), 5)
frame = study.draw(cell, study.CELLS[cell].n, 11); e = fit0.estimator
W = [c for c in frame if c not in ("Y", "A")]
print(cell, "n", study.CELLS[cell].n, "covariates", len(W), "folds", e.n_folds)
def show(tag, r):
    b = ov.omitted_variable_bounds(r, "ate", cf_y=.1, cf_d=.1, rho=1.0)
    print(f"{tag:58s} width {fit_configuration(r, 'ate').fitted_columns} licensed {b.limit_reading.licensed}")
import copy
def run(t, routing=False):
    x = copy.copy(e); x.treatment_learner = t
    if routing: x.outcome_learner = copy.deepcopy(e.outcome_learner).set_fit_request(sample_weight=True)
    r = x.fit(frame, outcome="Y", treatment="A", covariates=W); return r.single()
def LR(): return LogisticRegression(max_iter=3000)
def P(): return PolynomialFeatures(2, include_bias=False)
show("as in the study", fit0)
pipe = make_pipeline(P(), LR()); r = run(pipe); show("degree 2", r)
pipe.set_params(polynomialfeatures__degree=1); show("degree 2, pipeline then set to degree 1", r)
with sklearn.config_context(enable_metadata_routing=True):
    q = lambda m: m.set_fit_request(sample_weight=True)
    try:
        r = run(GridSearchCV(Pipeline([("poly", P()), ("model", q(RandomForestClassifier(50, min_samples_leaf=20, random_state=0)))]),
            {"model": [q(RandomForestClassifier(50, min_samples_leaf=20, random_state=0)), q(LR())]}, cv=3, scoring="neg_log_loss"), True)
        show("routing on, search with a forest template", r)
    except Exception as x: print("fails", type(x).__name__, str(x)[:200])
