"""Fix-18 Stage 4: the remedy arms (plan.md, Stage 4).

usage (from cleverly-tmle, PYTHONPATH=., OMP_NUM_THREADS=1):
    python run4.py ARM LANE LANES R OUT.jsonl     one lane of one arm; resumes from OUT
    python run4.py check [ARM ...]                one draw per arm (replicate 0), printed

Arms (all LTMLE, the registered folds, bounds and walk of stage12/run.py):
  4a  correct outcomes, default stack + targeted second-order logistic, n 8,000, Stage 3 seeds
  4b  the same at n 2,000, Stage 2 seeds
  4c  registered outcomes (QuasiBinomialGLM, LinearRegression), default stack + targeted,
      n 2,000, Stage 1b seeds, plans {natural, up, scale at 2}
  4d  correct outcomes, targeted logistic alone, n 8,000, Stage 3 seeds
  4e  correct outcomes, OracleLogOdds("scale at 2") (positive control), n 8,000, Stage 3 seeds
  4f  correct outcomes, default stack + a fine histogram boosting candidate, n 8,000, Stage 3 seeds
  4g  correct outcomes, OracleLogOdds("scale at 2"), n 2,000, Stage 2 seeds

Every stack is the default ensemble's own settings (resolve_learner: learner_folds inner folds,
clip (0, 1), n_jobs 1, no explicit seed, so the estimator seeds it exactly as it seeds the default)
plus one candidate. Per draw and contrast the line holds the estimate, SE, curve variance, P_n D0
and var(D0), and the node-2 fitted and true ratio of `scale at 2` in five dose bands."""
import json
import os
import sys
import time
import warnings
from pathlib import Path

import numpy as np
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "stage12"))
import run as s12  # noqa: E402

from cleverly.learners import SuperLearner, default_library  # noqa: E402
from cleverly.longitudinal import LTMLE  # noqa: E402
from tests.studies import canonical_longitudinal_mtp as lstudy  # noqa: E402
from tests.studies import longitudinal_mtp_common as c  # noqa: E402
from tests.studies import mtp_density_tails_fits as f  # noqa: E402
from tests.studies.fractional_glm import QuasiBinomialGLM  # noqa: E402

BANDS = ((0.0, 2.0), (2.0, 3.5), (3.5, 4.4), (4.4, 5.5), (5.5, 6.01))


class TargetedSecondOrder(BaseEstimator, ClassifierMixin):
    """Logistic regression on {a, a^2, a*h, a^2*h, h} of the stacked design [a, steps, H].

    The first column is the dose; every later column (step columns and history) enters on its
    own and times a and a^2: the location-scale log-odds form, at linear cost in the width."""

    def __init__(self, C: float = 100.0) -> None:
        self.C = C

    @staticmethod
    def _basis(X):
        X = np.asarray(X, dtype=float)
        a, h = X[:, :1], X[:, 1:]
        return np.hstack([a, a**2, h, a * h, a**2 * h])

    def fit(self, X, y, sample_weight=None):
        self.model_ = Pipeline([("scale", StandardScaler()),
                                ("model", LogisticRegression(C=self.C, max_iter=5000))])
        self.model_.fit(self._basis(X), np.asarray(y), model__sample_weight=sample_weight)
        self.classes_ = self.model_.classes_
        return self

    def predict_proba(self, X):
        return self.model_.predict_proba(self._basis(X))


def fine_boosting():
    return HistGradientBoostingClassifier(max_iter=400, learning_rate=0.05, max_leaf_nodes=31,
                                          min_samples_leaf=5, early_stopping=False)


def stack_plus(name, candidate):
    return SuperLearner(library=default_library("classification") + [(name, candidate)],
                        task="classification", n_folds=lstudy.LEARNER_FOLDS, clip=(0.0, 1.0),
                        n_jobs=1)


#: arm: (n, seed arm of stage12/run.py, outcome set, classifier, plans)
ARMS = {
    "4a": (8_000, "stage3", "correct", "stack_targeted", ("natural", "scale at 2")),
    "4b": (2_000, "stage2", "correct", "stack_targeted", ("natural", "scale at 2")),
    "4c": (2_000, "stage1b", "registered", "stack_targeted", ("natural", "up", "scale at 2")),
    "4d": (8_000, "stage3", "correct", "targeted", ("natural", "scale at 2")),
    "4e": (8_000, "stage3", "correct", "oracle", ("natural", "scale at 2")),
    "4f": (8_000, "stage3", "correct", "stack_fine_hgb", ("natural", "scale at 2")),
    "4g": (2_000, "stage2", "correct", "oracle", ("natural", "scale at 2")),
}


def estimator(arm):
    n, _, outcomes, clf, plans = ARMS[arm]
    if outcomes == "correct":
        outcome, pseudo = c.CorrectOutcome(), c.RichPseudo()
    else:
        outcome, pseudo = QuasiBinomialGLM(), LinearRegression()
    treatment = {"stack_targeted": lambda: stack_plus("targeted_second_order", TargetedSecondOrder()),
                 "targeted": TargetedSecondOrder,
                 "oracle": lambda: c.OracleLogOdds("scale at 2"),
                 "stack_fine_hgb": lambda: stack_plus("hgb_fine", fine_boosting())}[clf]()
    every = c.continuous_regimens()
    return LTMLE(
        {k: every[k] for k in plans}, reference="natural", outcome_learner=outcome,
        pseudo_learner=pseudo, treatment_learner=treatment, n_folds=f.LONGITUDINAL_FOLDS,
        learner_folds=lstudy.LEARNER_FOLDS, g_bounds=lstudy.G_BOUNDS, ratio="classifier",
        simultaneous=False, random_state=0, max_iter=f.MAX_ITER, tol=f.TOL,
    )


def frame_for(arm, rep):
    n, seed_arm, *_ = ARMS[arm]
    return c.sample_continuous(n, s12.seed(seed_arm, rep))


def record(arm, rep, frame, result, seconds):
    n = len(frame)
    out = dict(arm=arm, replicate=rep, n=n, seconds=seconds, contrasts={})
    for label in ARMS[arm][4][1:]:
        name = f"ate_regimen[{label} vs natural]"
        est = result[name]
        curve = np.asarray(result.influence_curves[name], dtype=float)
        d0 = c.continuous_eif(label, frame) - c.continuous_eif("natural", frame)
        out["contrasts"][label] = dict(
            estimate=float(est.psi), se=float(est.std_error),
            truth=float(c.continuous_truth(label) - c.continuous_truth("natural")),
            curve_var=float(curve.var(ddof=1)), pn_d0=float(d0.mean()), var_d0=float(d0.var(ddof=1)))
    w, a1, l2, a2 = (frame[k].to_numpy(float) for k in ("W", "A1", "L2", "A2"))
    true = c._node_ratio("scale at 2", 2, a2, c.mean2(w, a1, l2), a1)
    step = max(result.fits["scale at 2"].steps, key=lambda s: s.time)
    fitted = np.asarray(step.clever, dtype=float)
    out["bands"] = [[lo, hi, int(((a2 >= lo) & (a2 < hi)).sum()),
                     float(true[(a2 >= lo) & (a2 < hi)].mean()),
                     float(fitted[(a2 >= lo) & (a2 < hi)].mean())] for lo, hi in BANDS]
    out["ratio_max"] = float(fitted.max())
    out["ratio_at_max"] = int(np.isclose(fitted, fitted.max()).sum())
    out["ratio_l2"] = float(np.mean((fitted - true) ** 2))
    return out


def fit(arm, frame):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        result = estimator(arm).fit(frame, **f.LONGITUDINAL_COLUMNS)
    route = result.config.ratio_route
    if route is None or route.route != "classifier":
        raise RuntimeError(f"{arm}: ratio route resolved to {route!r}")
    return result


def check(arms):
    for arm in arms or tuple(ARMS):
        frame = frame_for(arm, 0)
        t, w = time.process_time(), time.time()
        result = fit(arm, frame)
        row = record(arm, 0, frame, result, time.time() - w)
        row["cpu_seconds"] = time.process_time() - t
        k = ARMS[arm][4][-1]
        cn = row["contrasts"][k]
        row["se2_over_curve_var_n"] = cn["se"] ** 2 / (cn["curve_var"] / len(frame))
        print(json.dumps(row), flush=True)


def main():
    if sys.argv[1] == "check":
        return check(tuple(sys.argv[2:]))
    arm, lane, lanes, R, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    done = set()
    if os.path.exists(out):
        done = {json.loads(line)["replicate"] for line in open(out) if line.strip()}
    with open(out, "a") as fh:
        for rep in range(lane, R, lanes):
            if rep in done:
                continue
            frame = frame_for(arm, rep)
            w = time.time()
            result = fit(arm, frame)
            fh.write(json.dumps(record(arm, rep, frame, result, time.time() - w)) + "\n")
            fh.flush()


if __name__ == "__main__":
    main()
