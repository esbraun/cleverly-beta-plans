"""X146 probe 01: the user-learner contract on the study API.

CatBoost, LightGBM, pipelines (with and without a ColumnTransformer) and a SuperLearner of them,
in the outcome and treatment slots, with pandas input carrying a categorical column, string
treatment labels, sampling weights and clusters. Records for each composition: completes or
the exception, the estimate, the label and the warnings.

Run: python -I p01_learner_contract.py  (from the cleverly-tmle venv)
"""

from __future__ import annotations

import traceback
import warnings

import numpy as np
import pandas as pd
from catboost import CatBoostClassifier, CatBoostRegressor
from lightgbm import LGBMClassifier, LGBMRegressor
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from cleverly import ATE, CausalStudy, PointTreatment, SuperLearner


def law(n: int = 1500, seed: int = 0, labels=("ctl", "trt")) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    w1 = rng.normal(size=n)
    w2 = rng.normal(size=n)
    region = rng.choice(["north", "south", "east"], size=n)
    shift = pd.Series(region).map({"north": 0.3, "south": -0.2, "east": 0.0}).to_numpy()
    a = rng.binomial(1, 1 / (1 + np.exp(-(0.5 * w1 + shift))))
    y = rng.binomial(1, 1 / (1 + np.exp(-(w1 - 0.5 * w2 + 0.8 * a + shift))))
    return pd.DataFrame(
        {
            "W1": w1,
            "W2": w2,
            "region": region,
            "A": np.where(a == 1, labels[1], labels[0]),
            "Y": y,
            "wt": rng.uniform(0.5, 2.0, size=n),
            "team": rng.integers(0, 60, size=n),
        }
    )


def cb_c():
    return CatBoostClassifier(iterations=100, depth=4, verbose=0, allow_writing_files=False, random_seed=1)


def cb_r():
    return CatBoostRegressor(iterations=100, depth=4, verbose=0, allow_writing_files=False, random_seed=1)


def lgb_c():
    return LGBMClassifier(n_estimators=100, verbose=-1, random_state=1)


def lgb_r():
    return LGBMRegressor(n_estimators=100, verbose=-1, random_state=1)


SLOTS = {
    "catboost": (cb_c, cb_c),
    "lightgbm": (lgb_c, lgb_c),
    "pipeline_scaler_logit": (
        lambda: make_pipeline(StandardScaler(), LogisticRegression()),
        lambda: make_pipeline(StandardScaler(), LogisticRegression()),
    ),
    "pipeline_columntransformer_by_name": (
        lambda: Pipeline(
            [
                ("prep", ColumnTransformer([("num", StandardScaler(), ["W1", "W2"]), ("cat", OneHotEncoder(), ["region"])])),
                ("fit", LogisticRegression()),
            ]
        ),
        lambda: Pipeline(
            [
                ("prep", ColumnTransformer([("num", StandardScaler(), ["W1", "W2"]), ("cat", OneHotEncoder(), ["region"])])),
                ("fit", LogisticRegression()),
            ]
        ),
    ),
    "pipeline_columntransformer_by_index": (
        lambda: Pipeline([("prep", ColumnTransformer([("num", StandardScaler(), [0, 1])], remainder="passthrough")), ("fit", LogisticRegression())]),
        lambda: Pipeline([("prep", ColumnTransformer([("num", StandardScaler(), [0, 1])], remainder="passthrough")), ("fit", LogisticRegression())]),
    ),
    "superlearner_cb_lgb_logit": (
        lambda: SuperLearner(library=[("cb", cb_c()), ("lgb", lgb_c()), ("logit", LogisticRegression())], n_folds=3, random_state=1),
        lambda: SuperLearner(library=[("cb", cb_c()), ("lgb", lgb_c()), ("logit", LogisticRegression())], n_folds=3, random_state=1),
    ),
}


def run(name, outcome_factory, treatment_factory, frame, design_kw, est_kw):
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        try:
            study = CausalStudy(frame, design=PointTreatment(**design_kw))
            effect = study.identify(ATE(reference=design_kw.get("_ref", "ctl")) if False else ATE(reference="ctl"))
            result = effect.estimate(
                outcome_learner=outcome_factory(),
                treatment_learner=treatment_factory(),
                n_folds=3,
                random_state=3,
                **est_kw,
            )
            row = result.to_frame().iloc[0]
            out = f"OK psi={row['psi']:.4f} se={row.get('se', float('nan')):.4f} support={row['support']}"
        except Exception as exc:  # noqa: BLE001
            tb = traceback.format_exc().strip().splitlines()
            out = f"FAIL {type(exc).__name__}: {str(exc)[:300]} | at {tb[-3].strip()[:160] if len(tb) > 2 else ''}"
    kinds = sorted({f"{w.category.__name__}: {str(w.message)[:120]}" for w in caught})
    print(f"[{name}] {out}")
    for k in kinds:
        print(f"    warn {k}")


if __name__ == "__main__":
    frame = law()
    base = dict(outcome="Y", treatment="A", adjustment=("W1", "W2", "region"))
    for variant, design_kw, est_kw in [
        ("plain", base, {}),
        ("weights", {**base, "weights": "wt"}, {}),
        ("cluster", {**base, "cluster": "team"}, {}),
    ]:
        print(f"=== {variant}")
        for name, (fo, ft) in SLOTS.items():
            run(f"{variant}/{name}", fo, ft, frame, design_kw, est_kw)
