"""Findings 1 and 2: the reading of a fit through the public API and through same-version copies.

    PYTHONPATH=. python routes_probe.py
Run from the root of a checkout. Prints the recorded columns, the uncounted models and the license.
"""

import copy
import pickle
import warnings

import numpy as np
from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LinearRegression, LogisticRegression

import cleverly.sensitivity.omitted_variable as ov
from cleverly.estimators import TMLE
from cleverly.estimators.serialize import dumps, loads
from cleverly.validation._interpretation import fit_configuration
from tests.studies import ovb_limit_plain as study

warnings.filterwarnings("ignore")
FRAME = study.draw("C5", 2000, 11)
logit = LogisticRegression(max_iter=2000)
forest = RandomForestClassifier(20, min_samples_leaf=30, random_state=0)
boost = HistGradientBoostingClassifier(max_iter=20, max_leaf_nodes=4, random_state=0)


def fit(treatment, frame=FRAME, outcome="Y", **options):
    names = {k: options.pop(k) for k in ("delta", "treatment_delta") if k in options}
    estimator = TMLE(
        outcome_learner=LinearRegression(),
        treatment_learner=treatment,
        q_bounds=study.Q_BOUNDS,
        estimands=("ate",),
        n_folds=5,
        simultaneous=False,
        random_state=0,
        **options,
    )
    return estimator.fit(frame, outcome=outcome, treatment="A", **names)


def show(label, result):
    result = result.single() if hasattr(result, "single") else result
    config = fit_configuration(result, "ate")
    try:
        b = ov.omitted_variable_bounds(result, "ate", cf_y=0.3, cf_d=0.2)
        read = b.limit_reading
        ends = f"{b.lower:.10f} {b.ci_lower:.10f} licensed {read.licensed if read else None}"
        ends += f" rva {b.rva_reading.licensed if b.rva_reading else None}"
    except Exception as error:
        ends = f"{type(error).__name__}: {str(error)[:90]}"
    models = sorted(getattr(config, "uncounted_models", {"no record"}))
    print(f"{label:34} columns {config.fitted_columns} uncounted {models} {ends}")


for method in ("isotonic", "sigmoid"):
    show(method, fit(CalibratedClassifierCV(logit, method=method)))
show("forest", fit(forest))
for repeats in (1, 3):
    whole = fit(forest, repeats=repeats)
    result = whole.single() if hasattr(whole, "single") else whole
    result.estimator.treatment_learner = logit
    if hasattr(result, "assessment_cache"):
        result.assessment_cache.clear()
    tag = f"forest, then logistic, repeats {repeats}"
    show(tag, result)
    show(tag + " pickle", pickle.loads(pickle.dumps(result)))
    show(tag + " dumps", loads(dumps(result)))
    show(tag + " copy", copy.copy(result))
    show(tag + " deepcopy", copy.deepcopy(result))
rng = np.random.default_rng(3)
seen = rng.uniform(size=len(FRAME)) < 0.9
gone = FRAME.assign(DA=seen.astype(float), A=FRAME["A"].where(seen))
lost = FRAME.assign(DY=seen.astype(float), Y=FRAME["Y"].where(seen))
for crossed in (True, False):
    more = {"missingness_learner": boost, "cross_fit": crossed}
    show(
        f"missing outcome, boosted response, crossed {crossed}",
        fit(logit, lost, delta="DY", **more),
    )
# A missing treatment is fitted in sample only.
for name, learner in (("logistic", logit), ("boosted", boost)):
    more = {"missingness_learner": learner, "cross_fit": False}
    show(f"missing treatment, {name} response", fit(logit, gone, treatment_delta="DA", **more))
