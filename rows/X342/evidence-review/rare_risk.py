"""Unconditional coverage of the five T12 targets under chosen cluster risks.

Run from the repository root:  PYTHONPATH=. python rare_risk.py CASE DRAWS [FIRST_SEED [ROWS_CSV]]
At the merge base, set PYTHONPATH to that checkout's `src` first, then this repository's root.
Treatment, covariates and clusters come from the study's own law module, and so does the fit.
"""
import dataclasses
import json
import sys

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.dummy import DummyClassifier

from tests.studies import _design_width_clusters_law as law

from cleverly.estimators import TMLE


class ArmMeans(ClassifierMixin, BaseEstimator):
    """The observed share of events of each treatment arm: an outcome model with no covariate."""

    def fit(self, X, y, sample_weight=None):
        X, y = np.asarray(X), np.asarray(y)
        self.classes_ = np.array([0, 1])
        binary = [j for j in range(X.shape[1]) if set(np.unique(X[:, j])) <= {0.0, 1.0}]
        (self.column_,) = binary
        self.means_ = np.array([y[X[:, self.column_] == a].mean() for a in (0, 1)])
        return self

    def predict_proba(self, X):
        one = self.means_[np.asarray(X)[:, self.column_].astype(int)]
        return np.column_stack([1 - one, one])


J40 = law.EDGE["j40"]
RARE = {"p": 0.04, "low": 0.375, "one": 0.5}
STUDY = None
CASES = {
    # name: (design, risks)
    "j40": (J40, RARE),
    "j40_1cov": (dataclasses.replace(J40, covariates=1), RARE),
    "j40_0cov": (dataclasses.replace(J40, covariates=0, mechanism="prior"), RARE),
    # Equal treatment shares: 3 columns on 40 clusters are inside the .20 limit and need no pair.
    "j40_equal": (dataclasses.replace(J40, treatment=("uniform", 0.5, 0.5), conditioned=False), RARE),
    "j150": (dataclasses.replace(J40, clusters=150), RARE),
    "j150_0cov": (dataclasses.replace(J40, clusters=150, covariates=0, mechanism="prior"), RARE),
    # The rare kind is absent as often as at 40 clusters, (1 - p)^150 = .96^40.
    "j150_absent": (dataclasses.replace(J40, clusters=150),
                    {"p": 1 - 0.96 ** (40 / 150), "low": 1 - 0.6 / 0.96 ** (40 / 150), "one": 0.5}),
    "j40_study": (J40, STUDY),
}


def fit(design, frame):
    """The study's fit, or the same call with learners that read no covariate."""
    if design.covariates:
        return law.fit(design, frame)
    return (
        TMLE(outcome_learner=ArmMeans(), treatment_learner=DummyClassifier(strategy="prior"),
             cross_fit=False, simultaneous=False, random_state=0, n_jobs=1,
             estimands=law.TARGETS, reference=0)
        .fit(frame, outcome="Y", treatment="A", covariates=["W0"], id="cluster").single()
    )


def draw(design, risks, seed):
    rng = np.random.default_rng(seed)
    codes = law.cluster_codes(design)
    a, _ = law.draw_treatment(design, rng)
    k = max(design.covariates, 1)  # a fit needs a covariate, even one that no learner reads
    w = rng.normal(size=(design.clusters, k))
    J = design.clusters
    if risks is None:
        zero, one, rare = rng.uniform(0.1, 0.7, J), rng.uniform(0.2, 0.8, J), 0
    else:
        hit = rng.random(J) < risks["p"]
        zero, one, rare = np.where(hit, 1.0, risks["low"]), np.full(J, risks["one"]), int(hit.sum())
    frame = pd.DataFrame(w[codes], columns=[f"W{j}" for j in range(k)])
    frame["A"] = a
    frame["Y"] = (rng.random(design.rows) < np.where(a == 1, one[codes], zero[codes])).astype(float)
    frame["cluster"] = codes
    return frame, rare


def main():
    name, draws = sys.argv[1], int(sys.argv[2])
    first = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    design, risks = CASES[name]
    rows = []
    for seed in range(first, first + draws):
        frame, rare = draw(design, risks, 34_200_000 + seed)
        result = fit(design, frame)
        for target in law.TARGETS:
            item = result[target]
            value, truth = law.reading(item, target)
            low, high = item.ci
            rows.append((seed, rare, target, value - truth, item.std_error,
                         low <= law.TRUTH[target] <= high,
                         item.support.label == "supported", item.support.row))
    table = pd.DataFrame(rows, columns=["seed", "rare", "target", "error", "se", "covered", "ok", "row"])
    if len(sys.argv) > 4:
        table.to_csv(sys.argv[4], index=False)
    out = {"case": name, "draws": draws, "rows": sorted(set(map(str, table["row"])))}
    for target, part in table.groupby("target", sort=False):
        cover = part["covered"].mean()
        out[target] = {
            "coverage": round(cover, 4), "mc_se": round((cover * (1 - cover) / draws) ** 0.5, 4),
            "se_ratio": round(part["se"].mean() / part["error"].std(ddof=1), 4),
            "bias_sd": round(part["error"].mean() / part["error"].std(ddof=1), 3),
            "supported": round(part["ok"].mean(), 4),
            "coverage_none_rare": round(part.loc[part["rare"] == 0, "covered"].mean(), 4),
            "coverage_some_rare": round(part.loc[part["rare"] > 0, "covered"].mean(), 4),
        }
    out["share_no_rare"] = round(float((table["rare"] == 0).mean()), 4)
    print(json.dumps(out))


if __name__ == "__main__":
    main()
