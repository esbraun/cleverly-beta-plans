"""Fix-18 pre-freeze probe: a second-order candidate whose L1 penalty is chosen by grouped CV.

On the matched continuous law only (Stage 4's 4b draws: n 2,000, Stage 2 seeds), so law H stays
blind.  The stack is the new default's (grouped lasso) with the fixed-ridge candidates replaced
by one candidate: the same basis, scaled, then LogisticRegressionCV (L1, the default lasso's
grid) on unit-grouped inner folds.

usage (from cleverly-tmle, PYTHONPATH=., OMP_NUM_THREADS=1):
    python cvprobe.py LANE LANES R OUT.jsonl
"""
import json
import os
import sys
import time
import warnings
from pathlib import Path

import numpy as np
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.linear_model import LogisticRegressionCV
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "stage4"))
import run4  # noqa: E402

from cleverly.learners import SuperLearner, default_library  # noqa: E402
from cleverly.learners.library import DoseSecondOrder, UnitGroupedLogisticCV  # noqa: E402
from cleverly.longitudinal import LTMLE  # noqa: E402
from tests.studies import canonical_longitudinal_mtp as lstudy  # noqa: E402
from tests.studies import longitudinal_mtp_common as c  # noqa: E402
from tests.studies import mtp_density_tails_fits as f  # noqa: E402


class SecondOrderCV(ClassifierMixin, BaseEstimator):
    def __init__(self, dose_columns=(0,)):
        self.dose_columns = dose_columns

    def fit(self, X, y, sample_weight=None, groups=None):
        basis = DoseSecondOrder(self.dose_columns)
        x = np.asarray(X, dtype=float)
        basis.dose_mean_ = x[:, list(self.dose_columns)].mean(axis=0)
        self.basis_ = basis
        cv = 5
        if groups is not None:
            cv = list(GroupKFold(n_splits=5).split(x, y, groups=np.asarray(groups)))
        self.model_ = Pipeline([
            ("scale", StandardScaler()),
            ("model", LogisticRegressionCV(Cs=np.logspace(-3, 2, 8), cv=cv, l1_ratios=(1.0,),
                                           solver="saga", scoring="neg_log_loss",
                                           max_iter=2000, use_legacy_attributes=False)),
        ])
        self.model_.fit(basis._features(x), np.asarray(y), model__sample_weight=sample_weight)
        self.classes_ = self.model_.classes_
        return self

    def predict_proba(self, X):
        return self.model_.predict_proba(self.basis_._features(X))


WEIGHTS = []


class Recording(SuperLearner):
    def fit(self, X, y, sample_weight=None, *, groups=None):
        out = super().fit(X, y, sample_weight, groups=groups)
        WEIGHTS.append([float(v) for v in np.asarray(self.coef_)])
        return out


def stack():
    library = []
    for name, est in default_library("classification"):
        library.append((name, UnitGroupedLogisticCV(est) if name == "lasso" else est))
    library.append(("second_order_cv", SecondOrderCV()))
    return Recording(library=library, task="classification", n_folds=lstudy.LEARNER_FOLDS,
                     clip=(0.0, 1.0), n_jobs=1)


def estimator():
    every = c.continuous_regimens()
    return LTMLE(
        {k: every[k] for k in ("natural", "scale at 2")}, reference="natural",
        outcome_learner=c.CorrectOutcome(), pseudo_learner=c.RichPseudo(),
        treatment_learner=stack(), n_folds=f.LONGITUDINAL_FOLDS,
        learner_folds=lstudy.LEARNER_FOLDS, g_bounds=lstudy.G_BOUNDS, ratio="classifier",
        simultaneous=False, random_state=0, max_iter=f.MAX_ITER, tol=f.TOL,
    )


def main():
    lane, lanes, R, out = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    done = set()
    if os.path.exists(out):
        done = {json.loads(line)["replicate"] for line in open(out) if line.strip()}
    with open(out, "a") as fh:
        for rep in range(lane, R, lanes):
            if rep in done:
                continue
            frame = run4.frame_for("4b", rep)
            w = time.time()
            WEIGHTS.clear()
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                result = estimator().fit(frame, **f.LONGITUDINAL_COLUMNS)
            row = run4.record("4b", rep, frame, result, time.time() - w)
            row["arm"] = "cv"
            row["weights"] = WEIGHTS[:]
            fh.write(json.dumps(row) + "\n")
            fh.flush()


if __name__ == "__main__":
    main()
