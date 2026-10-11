import time
import warnings

import cleverly

assert "cleverly-tmle-beta-x20" in cleverly.__file__, cleverly.__file__
from sklearn.linear_model import LinearRegression, LogisticRegression

from cleverly.datasets import make_longitudinal, make_longitudinal_survival
from cleverly.longitudinal import LTMLE

warnings.simplefilter("ignore")
for maker, kw in (
    (make_longitudinal, dict(outcome="Y", time_varying=[[], ["L2"]])),
    (make_longitudinal_survival, dict(outcome=["Y1", "Y2"], time_varying=[[], ["L2"]])),
):
    for n in (500, 1000):
        frame, _ = maker(n=n, seed=0)
        for folds in (1, 5):
            est = LTMLE(
                {"always": 1, "never": 0},
                n_folds=folds,
                random_state=0,
                simultaneous=False,
                outcome_learner=LogisticRegression(max_iter=1000)
                if maker is make_longitudinal_survival
                else LinearRegression(),
                pseudo_learner=LinearRegression(),
                treatment_learner=LogisticRegression(max_iter=1000),
                censoring_learner=LogisticRegression(max_iter=1000),
            )
            t = time.perf_counter()
            reps = 5
            for _ in range(reps):
                est.fit(
                    frame,
                    treatment=["A1", "A2"],
                    baseline=["W1", "W2"],
                    censoring=["C1", "C2"],
                    **kw,
                )
            print(maker.__name__, n, folds, round((time.perf_counter() - t) / reps, 3), "s/fit")
