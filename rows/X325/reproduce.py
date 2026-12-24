"""Run against cleverly-tmle b8da26d12e79 with its src on PYTHONPATH."""
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

from cleverly.estimators import TMLE
from cleverly.exceptions import CapabilityError
from cleverly.sensitivity import omitted_variable_bounds


def fit(name, varying_arm=False, varying_score=False, clustered=True):
    j, k = np.divmod(np.arange(240), 8)
    w = j % 2
    a = (k < (3 + 2 * w if varying_arm else 4)).astype(int)
    y = ((3 * k + j) % 7 < 2 + a + w).astype(int)
    frame = pd.DataFrame(dict(J=j, W=w, A=a, Y=y))
    args = dict(id="J") if clustered else {}
    options = {}
    if name == "att":
        score = 0.25 + 0.5 * w if varying_score else np.full(len(w), 0.5)
        print("arm", np.unique(np.bincount(j, a)), "score", np.unique(np.bincount(j, score)))
        args.update(treatment_probabilities=score)
        options.update(conditional_form="known_score")
    return TMLE(
        outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(),
        cross_fit=True, n_folds=3, cv_evaluation=True, estimands=(name,),
        simultaneous=False, random_state=0, **options
    ).fit(frame, outcome="Y", treatment="A", covariates=["W"], **args).single()


for clustered in (True, False):
    result = fit("ate", clustered=clustered)
    bound = omitted_variable_bounds(result, "ate", cf_y=0, cf_d=0, level=0.975)
    print("clustered", clustered, "interval", tuple(map(float, result.estimates["ate"].ci)),
          "limits", float(bound.ci_lower), float(bound.ci_upper))

for varying_arm in (False, True):
    try:
        print("accepted", fit("att", varying_arm, not varying_arm).estimates["att"].ci)
    except CapabilityError as error:
        print("refused", error)
