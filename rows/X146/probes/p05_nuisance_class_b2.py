"""X146 probe 05: nuisance_class readings and the B2 in-sample label (C5).

For each learner: its nuisance_class reading, and the support label of an in-sample
(cross_fit=False) and a cross-fitted binary-outcome ATE. B2 promises: an in-sample fit with any
learner that does not read donsker shows its interval as experimental; cross-fitting keeps the
row's label; a class that declares cleverly_learner_family = "donsker" reads donsker.

Run: python -I p05_nuisance_class_b2.py
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from catboost import CatBoostClassifier
from lightgbm import LGBMClassifier
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression, LogisticRegressionCV
from sklearn.model_selection import GridSearchCV
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, SplineTransformer, StandardScaler

from cleverly import ATE, CausalStudy, PointTreatment, SuperLearner
from cleverly._support import nuisance_class


class DeclaredCatBoost(CatBoostClassifier):
    cleverly_learner_family = "donsker"


def law(n=800, seed=0):
    rng = np.random.default_rng(seed)
    w = rng.normal(size=(n, 2))
    a = rng.binomial(1, 1 / (1 + np.exp(-0.5 * w[:, 0])))
    y = rng.binomial(1, 1 / (1 + np.exp(-(w[:, 0] + 0.5 * a))))
    return pd.DataFrame({"W1": w[:, 0], "W2": w[:, 1], "A": a, "Y": y})


LEARNERS = {
    "LogisticRegression": lambda: LogisticRegression(),
    "LogisticRegressionCV": lambda: LogisticRegressionCV(Cs=4),
    "Pipeline(Scaler, Logit)": lambda: make_pipeline(StandardScaler(), LogisticRegression()),
    "Pipeline(Spline, Logit)": lambda: make_pipeline(SplineTransformer(), LogisticRegression()),
    "Pipeline(Poly2, Logit)": lambda: make_pipeline(PolynomialFeatures(2), LogisticRegression()),
    "Pipeline(ColumnTransformer, Logit)": lambda: make_pipeline(ColumnTransformer([("s", StandardScaler(), [0, 1])]), LogisticRegression()),
    "GridSearchCV(Logit)": lambda: GridSearchCV(LogisticRegression(), {"C": [0.1, 1.0]}, cv=3),
    "SuperLearner(Logit, LogitCV)": lambda: SuperLearner(library=[("a", LogisticRegression()), ("b", LogisticRegressionCV(Cs=3))], n_folds=3),
    "SuperLearner(Logit, CatBoost)": lambda: SuperLearner(library=[("a", LogisticRegression()), ("b", CatBoostClassifier(iterations=30, verbose=0, allow_writing_files=False))], n_folds=3),
    "CatBoost": lambda: CatBoostClassifier(iterations=50, verbose=0, allow_writing_files=False),
    "CatBoost declared donsker": lambda: DeclaredCatBoost(iterations=50, verbose=0, allow_writing_files=False),
    "LightGBM": lambda: LGBMClassifier(n_estimators=50, verbose=-1),
    "HGB": lambda: HistGradientBoostingClassifier(max_iter=50),
}


if __name__ == "__main__":
    frame = law()
    effect = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2"))).identify(ATE(reference=0))
    for name, make in LEARNERS.items():
        labels = []
        for cross in (False, True):
            try:
                r = effect.estimate(outcome_learner=make(), treatment_learner=make(), cross_fit=cross, n_folds=3, random_state=1)
                row = r.to_frame().iloc[0]
                labels.append(f"{row['support']}")
            except Exception as exc:  # noqa: BLE001
                labels.append(f"FAIL {type(exc).__name__}: {str(exc)[:120]}")
        print(f"{name:38s} class={nuisance_class(make()):10s} in_sample={labels[0]:14s} cross_fit={labels[1]}")
