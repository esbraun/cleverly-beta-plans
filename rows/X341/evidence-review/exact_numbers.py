"""Finding 6: every number of a dozen varied fits, as exact hexadecimal floats.

    PYTHONPATH=.:src python exact_numbers.py > OUT.txt
Run once from the root of each of the two checkouts, and compare the two files.
"""

import sys
import warnings

import numpy as np
from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import HistGradientBoostingClassifier as Boost
from sklearn.ensemble import HistGradientBoostingRegressor as BoostR
from sklearn.ensemble import RandomForestClassifier as Forest
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, SplineTransformer

import cleverly
import cleverly.sensitivity.omitted_variable as ov
from cleverly.estimators import TMLE
from cleverly.interventions import LearnedRule
from cleverly.learners import SuperLearner
from cleverly.sensitivity import missingness_tilt
from tests.studies import ovb_limit_plain as study

warnings.filterwarnings("ignore")
print(cleverly.__file__, file=sys.stderr)


def logit():
    return LogisticRegression(max_iter=2000)


def boost(cls=Boost):
    return cls(max_iter=20, max_leaf_nodes=4, random_state=0)


def forest():
    return Forest(20, min_samples_leaf=30, random_state=0)


KEEP = {"q_bounds": study.Q_BOUNDS}
same = PolynomialFeatures(1, include_bias=False)
FITS = {
    "logistic": ("C5", LinearRegression(), logit(), KEEP),
    "boosted treatment": ("C5", LinearRegression(), boost(), KEEP),
    "forest treatment": ("C5", LinearRegression(), forest(), KEEP),
    "boosted outcome": ("C5", boost(BoostR), logit(), KEEP),
    "isotonic": (
        "C5",
        LinearRegression(),
        CalibratedClassifierCV(logit(), method="isotonic"),
        KEEP,
    ),
    "ensemble": ("C5", LinearRegression(), SuperLearner([logit(), forest()], n_folds=2), KEEP),
    "identity step": (
        "C5",
        make_pipeline(same, SplineTransformer(2, degree=1), LinearRegression()),
        logit(),
        KEEP,
    ),
    "binary": ("B5", logit(), logit(), {}),
    "binary boosted": ("B5", boost(), boost(), {}),
    "in sample": ("C5", LinearRegression(), logit(), {**KEEP, "cross_fit": False}),
    "in-sample identity step": (
        "B5",
        make_pipeline(same, SplineTransformer(2, degree=1), logit()),
        logit(),
        {"cross_fit": False},
    ),
    "repeats": ("C5", LinearRegression(), forest(), {**KEEP, "repeats": 3}),
    "learned rule": (
        "B5",
        logit(),
        boost(),
        {"learned_rule": LearnedRule(), "cv_evaluation": True, "estimands": None},
    ),
    "missing outcome": ("B5", boost(), logit(), {"missing": True}),
    "missing outcome, boosted response": (
        "B5",
        logit(),
        logit(),
        {"missing": True, "missingness_learner": boost()},
    ),
}


def show(name, *values):
    for value in values:
        for item in np.atleast_1d(np.asarray(value, dtype=object)):
            text = float(item).hex() if isinstance(item, (float, np.floating)) else str(item)
            print(name, text)


for name, (cell, outcome, treatment, options) in FITS.items():
    options = dict(options)
    frame = study.draw(cell, 2000, 11)
    kwargs = {}
    if options.pop("missing", False):
        seen = np.random.default_rng(5).uniform(size=len(frame)) < 0.85
        frame = frame.assign(Seen=seen.astype(float), Y=frame["Y"].where(seen))
        kwargs = {"delta": "Seen"}
    settings = {"estimands": ("ate", "atc", "att", "ey1"), "n_folds": 5, **options}
    if settings["estimands"] is None:
        del settings["estimands"]
    estimator = TMLE(
        outcome_learner=outcome,
        treatment_learner=treatment,
        simultaneous=False,
        random_state=0,
        **settings,
    )
    fit = estimator.fit(frame, outcome="Y", treatment="A", **kwargs).single()
    for key, item in fit.estimates.items():
        show(f"{name}/{key}", item.psi, item.std_error, *item.ci)
        for level in (0.95, 0.975):
            for cf_y, cf_d in ((0.03, 0.03), (0.3, 0.2)):
                try:
                    b = ov.omitted_variable_bounds(fit, key, cf_y=cf_y, cf_d=cf_d, level=level)
                    show(f"{name}/{key}/bound", b.lower, b.upper, b.ci_lower, b.ci_upper)
                except Exception as error:
                    print(f"{name}/{key}/bound", type(error).__name__, str(error)[:60])
        try:
            value = ov.robustness_value(fit, key)
            show(f"{name}/{key}/rv", *[v for v in value.values() if isinstance(v, float)])
        except Exception as error:
            print(f"{name}/{key}/rv", type(error).__name__, str(error)[:60])
    if kwargs:
        table = missingness_tilt(fit, [-1.0, 0.0, 1.0, 2.0], estimands=["ey1"])
        frame = table if hasattr(table, "columns") else table.to_frame()
        for column in frame.columns:
            show(f"{name}/tilt/{column}", *frame[column].tolist())
