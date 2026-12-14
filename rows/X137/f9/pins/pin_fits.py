"""X137 part 2a pins: estimates and influence curves of the three pinned fits.

Run with PYTHONPATH=<cleverly checkout>/src; prints JSON with exact hashes and values.
"""
import hashlib, json, sys, warnings
from typing import Any
import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.datasets import make_longitudinal, make_longitudinal_survival
from cleverly.longitudinal import LTMLE, SDR

REGIMENS = {"always": 1, "never": 0, "first": (1, 0)}


def _logit() -> LogisticRegression:
    return LogisticRegression(max_iter=1000)


def _fit(kind: str, n_jobs: int = 1, folds: int = 3, outcome_learner: Any = None) -> Any:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        if kind in ("iterated_mean", "sdr"):
            frame, _ = make_longitudinal(n=400, seed=12)
            engine = (SDR if kind == "sdr" else LTMLE)(
                REGIMENS,
                reference="never",
                outcome_learner=outcome_learner or LinearRegression(),
                pseudo_learner=LinearRegression(),
                treatment_learner=_logit(),
                censoring_learner=_logit(),
                n_folds=folds,
                random_state=5,
                n_jobs=n_jobs,
            )
            return engine.fit(
                frame,
                outcome="Y",
                treatment=["A1", "A2"],
                baseline=["W1", "W2"],
                time_varying=[[], ["L2"]],
                censoring=["C1", "C2"],
            )
        frame, _ = make_longitudinal_survival(n=400, seed=12)
        engine = LTMLE(
            REGIMENS,
            reference="never",
            outcome_learner=_logit(),
            pseudo_learner=LinearRegression(),
            treatment_learner=_logit(),
            censoring_learner=_logit(),
            survival_model="hazard",
            targeting="one_step",
            n_folds=folds,
            random_state=5,
            n_jobs=n_jobs,
        )
        return engine.fit(
            frame,
            outcome=["Y1", "Y2"],
            treatment=["A1", "A2"],
            baseline=["W1", "W2"],
            time_varying=[[], ["L2"]],
            censoring=["C1", "C2"],
        )



out = {}
for kind in ("iterated_mean", "sdr", "hazard"):
    for n_jobs in (1, 2):
        r = _fit(kind, n_jobs=n_jobs)
        rec = {"psi": {k: float(v.psi) for k, v in r.estimates.items()},
               "variance": {k: float(v.variance) for k, v in r.estimates.items()},
               "ic_sum_sq": {k: float(np.dot(v, v)) for k, v in r.influence_curves.items()},
               "ic_sha": {k: hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()[:16] for k, v in r.influence_curves.items()},
               "est_sha": hashlib.sha256(repr([(k, v.psi, v.variance) for k, v in r.estimates.items()]).encode()).hexdigest()[:16]}
        out[f"{kind}/{n_jobs}"] = rec
json.dump(out, sys.stdout, indent=1, sort_keys=True)
