"""X148-F7 B2 fixed-input reconstruction and V-only variant. See R-cluster-fold.md."""

import json
import traceback
import warnings
from itertools import combinations

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator
from sklearn.dummy import DummyClassifier, DummyRegressor
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from cleverly.estimators import TMLE
from cleverly.learners import SuperLearner

NAMES = ("ate", "ey1", "ey0")
GRADIENT = np.array([1.0, -1.0])
RTOL, ATOL = 1e-12, 1e-15


# Reconstruct tests/conftest.py's two adaptive candidates and FAST_KWARGS in
# the src-only checkout. Fresh objects for each case, as in isolated fits.
class _AdaptiveMean(BaseEstimator):
    def fit(self, X, y, sample_weight=None):
        self.model_ = (
            DummyClassifier(strategy="prior")
            if np.unique(np.asarray(y)).size <= 2
            else DummyRegressor(strategy="mean")
        )
        self.model_.fit(X, y, sample_weight=sample_weight)
        return self

    def predict(self, X):
        return self.model_.predict(X)

    def predict_proba(self, X):
        return self.model_.predict_proba(X)


def logistic():
    return Pipeline([
        ("scale", StandardScaler()),
        ("model", LogisticRegression(C=1e6, max_iter=1000)),
    ])


class _AdaptiveGLM(BaseEstimator):
    def fit(self, X, y, sample_weight=None):
        if np.unique(np.asarray(y)).size <= 2:
            self.model_ = logistic()
            kwargs = {} if sample_weight is None else {"model__sample_weight": sample_weight}
            self.model_.fit(X, y, **kwargs)
        else:
            self.model_ = LinearRegression().fit(X, y, sample_weight=sample_weight)
        return self

    def predict(self, X):
        return self.model_.predict(X)

    def predict_proba(self, X):
        return self.model_.predict_proba(X)


def fixture(v):
    # tests/unit/test_cv_targeting.py::clustered_report
    rng = np.random.default_rng(3)
    cluster = np.repeat(np.arange(40), 10)
    effect = rng.normal(size=40)[cluster]
    w1 = rng.normal(size=cluster.size)
    w2 = rng.normal(size=cluster.size)
    a = rng.binomial(1, 1.0 / (1.0 + np.exp(-0.4 * w1)))
    y = rng.binomial(1, 1.0 / (1.0 + np.exp(-(0.5 * a + w1 + effect))))
    frame = pd.DataFrame({"Y": y, "A": a, "W1": w1, "W2": w2, "cluster": cluster})
    learner = TMLE(
        outcome_learner=SuperLearner(
            library=[("mean", _AdaptiveMean()), ("glm", _AdaptiveGLM())],
            task=None, meta_learner="nnls", n_folds=3, clip=(0.0, 1.0), random_state=None,
        ),
        treatment_learner=SuperLearner(
            library=[("mean", DummyClassifier(strategy="prior")), ("glm", logistic())],
            task="classification", n_folds=3, clip=(0.0, 1.0), random_state=None,
        ),
        learner_folds=3, random_state=0, simultaneous=False,
        cv_evaluation=True, n_folds=v, estimands=NAMES,
    )
    report = learner.fit(
        frame, outcome="Y", treatment="A", covariates=["W1", "W2"], id="cluster"
    ).single()
    return cluster, report


def pair_sum(sums):
    # sum_{j<k} (S_j-S_k)(S_j-S_k)' / (J-1) = J * sample covariance.
    if len(sums) < 2:
        raise ValueError("fewer than two independent clusters")
    return sum(np.outer(a - b, a - b) for a, b in combinations(sums, 2)) / (len(sums) - 1)


def partition_ok(partition, cluster, validation):
    return bool(
        partition is not None and partition.form == "second_moment"
        and np.array_equal(partition.cluster, cluster)
        and len(partition.folds) == len(validation)
        and all(np.array_equal(np.sort(ix), expected)
                for ix, expected in zip(partition.folds, validation, strict=True))
    )


def describe(est, cluster, validation):
    s = est.support
    return {
        "psi": float(est.psi), "variance": float(est.variance),
        "rule": est.covariance_rule, "partition_matches": partition_ok(
            est.partition, cluster, validation
        ),
        "inference": est.inference, "supplies_inference": bool(est.supplies_inference),
        "support": {"label": s.label, "row": s.row, "evidence": s.evidence,
                    "reason": s.reason, "limits": s.limits},
    }


def agrees(x, y):
    return bool(np.allclose(x, y, rtol=RTOL, atol=ATOL, equal_nan=False))


def check(v, row):
    cluster, fit = fixture(v)
    plan = fit.split_plan
    if (plan.n_repeats != 1 or plan.n != len(cluster) or plan.n_folds != v
            or not fit.config.cv_evaluation or not np.array_equal(fit.data.cluster, cluster)):
        raise ValueError("unexpected fitted repeat, folds, evaluation or cluster assignment")
    assignments = np.asarray(plan.assignments[0])
    validation = [np.flatnonzero(assignments == f) for f in range(v)]
    labels = assignments[::10]
    if not np.array_equal(assignments, np.repeat(labels, 10)):
        raise ValueError("a cluster spans validation folds")
    row.update(cluster_folds=labels.tolist(), clusters_per_fold=np.bincount(labels).tolist(),
               source_fingerprint=plan.source_fingerprint)
    estimates = {name: describe(fit[name], cluster, validation) for name in NAMES}
    row["estimates"] = estimates
    curves = np.column_stack([fit[name].influence_curve for name in NAMES])
    if curves.shape != (400, 3) or not np.isfinite(curves).all():
        raise ValueError("incomplete or nonfinite influence curves")
    # Independent of estimate partitions and all library variance/covariance helpers.
    sums = np.stack([curves[cluster == j].sum(axis=0) for j in range(40)])
    row["cluster_sums"] = sums.tolist()
    oracle = sum(pair_sum(sums[labels == f]) for f in range(v)) / len(cluster)**2
    global_old = pair_sum(sums) / len(cluster)**2
    reported = np.array([estimates[name]["variance"] for name in NAMES])
    expected = np.diag(oracle)
    if not np.all(expected > 0) or not np.all(reported > 0):
        raise ValueError("nonpositive reference or reported variance")
    old_ratio = float(GRADIENT @ global_old[1:, 1:] @ GRADIENT / expected[0])
    row.update(oracle=oracle.tolist(), global_old=global_old.tolist(),
               global_diagonal_relative_error=(np.diag(global_old) / expected - 1).tolist(),
               global_contrast_to_oracle_ate=old_ratio)
    joint = np.asarray(fit.covariance(list(NAMES)), dtype=float)
    row["covariance"] = joint.tolist()
    if joint.shape != (3, 3) or not np.isfinite(joint).all():
        raise ValueError("wrong covariance shape or nonfinite covariance")
    row.update(max_matrix_abs_error=float(np.max(np.abs(joint - oracle))),
               diagonal_relative_error=(np.diag(joint) / reported - 1).tolist())
    diff = fit.contrast(lambda p: p[0] - p[1], ["ey1", "ey0"],
                        gradient=lambda p: GRADIENT.copy())
    estimates["ey1-ey0"] = describe(diff, cluster, validation)
    delta = float(GRADIENT @ oracle[1:, 1:] @ GRADIENT)
    row.update(contrast_to_ate=float(diff.variance / reported[0]), oracle_delta=delta,
               max_ate_curve_error=float(np.max(np.abs(curves[:, 0] - curves[:, 1] + curves[:, 2]))))
    row["controls"] = {
        "retired_ate_separates": bool(abs(global_old[0, 0] / expected[0] - 1) > 1e-3),
        "retired_contrast_separates": abs(old_ratio - 1) > 1e-3,
    }
    row["checks"] = {
        "rule_and_partition": all(e["rule"] == "fold_evaluated" and e["partition_matches"]
                                  for e in estimates.values()),
        "full_matrix": agrees(joint, oracle),
        "diagonal_vs_reported": agrees(np.diag(joint), reported),
        "reported_vs_oracle": agrees(reported, expected),
        "ate_point": agrees(diff.psi, fit["ate"].psi),
        "ate_curve": agrees(curves[:, 1] - curves[:, 2], curves[:, 0]),
        "contrast_curve": agrees(diff.influence_curve, curves[:, 1] - curves[:, 2]),
        "contrast_vs_ate": agrees(diff.variance, reported[0]),
        "contrast_vs_oracle": agrees(diff.variance, delta),
        "delta_vs_ate_oracle": agrees(delta, expected[0]),
    }


def main():
    complete = True
    for v, case in [(4, "B2 reconstruction"), (5, "changed V only")]:
        row = {"finding": "X148-F7", "case": case, "frame_seed": 3, "fit_seed": 0,
               "V": v, "names": NAMES, "n": 400, "clusters": 40, "cluster_size": 10,
               "rtol": RTOL, "atol": ATOL}
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            try:
                check(v, row)
                row["state"] = ("hold_control" if not all(row["controls"].values())
                                else "agreement" if all(row["checks"].values()) else "discrepancy")
            except Exception as exc:
                row.update(state="hold_exception", error=type(exc).__name__, message=str(exc))
                traceback.print_exc()
                complete = False
        row["warnings"] = [{"type": w.category.__name__, "message": str(w.message)} for w in caught]
        try:
            payload = json.dumps(row, allow_nan=False)
        except (ValueError, TypeError) as exc:
            # Preserve the observations and collect the other predeclared case.
            row.update(state="hold_serialization", message=str(exc))
            payload = json.dumps(json.loads(json.dumps(row, default=str), parse_constant=str),
                                 allow_nan=False)
            complete = False
        print(payload, flush=True)
    return 0 if complete else 1


if __name__ == "__main__":
    raise SystemExit(main())
