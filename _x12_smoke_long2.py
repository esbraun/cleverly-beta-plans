import traceback
import warnings

import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression

import tests.discrete_law_longitudinal_mtp as law
import tests.longitudinal_mtp as mtp
from cleverly.longitudinal import LTMLE

warnings.simplefilter("ignore")
frame = law.sample(800, 5)
columns = dict(
    outcome="Y",
    treatment=["A1", "A2"],
    baseline=["W"],
    time_varying=[[], ["L2"]],
    continuous_treatment=["A1", "A2"],
)
with mtp.exact_bins():
    result = LTMLE(
        mtp.regimens(("natural", "up", "random", "up then history")),
        outcome_learner=LogisticRegression(max_iter=1000),
        pseudo_learner=LinearRegression(),
        treatment_learner=LogisticRegression(max_iter=1000),
        n_folds=1,
        random_state=1,
        n_bootstrap=5,
    ).fit(frame, **columns)


def attempt(label, fn):
    try:
        out = fn()
        print("OK", label, str(out)[:400].replace("\n", " | "))
    except Exception:
        print("FAIL", label)
        traceback.print_exc(limit=-4, file=__import__("sys").stdout)


attempt("summary", lambda: result.summary())
attempt("diagnostics", lambda: result.diagnostics())
attempt("support", lambda: result.diagnostics.support())
attempt("nuisance", lambda: result.diagnostics.nuisance_models())
from cleverly.longitudinal.estimator import longitudinal_truncation_curve

attempt("truncation", lambda: longitudinal_truncation_curve(result, bounds=[0.01, 0.05]))
attempt("contrast", lambda: result.contrast("ey_regimen[up]", "ey_regimen[random]"))
attempt("assess", lambda: result.assess())
from cleverly.estimators.serialize import dumps, loads

attempt("serialize", lambda: loads(dumps(result)).psi("ey_regimen[up]"))
