"""X146 probe 11: coverage gaps the findings review named.

A. keep_learners beyond point TMLE: DRTMLE, AdaptiveIPTW, LTMLE (numbers equal on and off, keys,
   save/load round trip of the kept learners) and the documented refusal on CTMLE.
B. Deep seeding (seed_unset): an unset random_state in a pipeline step and in a Super Learner
   candidate takes the fit's seed; an explicit seed is kept; the global seed does not move a
   seeded fit.
C. UngroupedResamplingWarning under clusters: GridSearchCV, HGB with early stopping, LightGBM
   (no internal resampling, so no warning).
D. An untasked SuperLearner in classification roles: a 3-arm point treatment, LTMLE treatment
   and censoring.

Run: python -I p11_review_gaps.py
"""

from __future__ import annotations

import os
import tempfile
import traceback
import warnings

import numpy as np
import pandas as pd
from lightgbm import LGBMClassifier
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.model_selection import GridSearchCV
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

import cleverly
from cleverly import SuperLearner
from cleverly.datasets import make_longitudinal
from cleverly.estimators import CTMLE, DRTMLE, TMLE, AdaptiveIPTW
from cleverly.learners import GLM
from cleverly.learners._fitting import seed_unset
from cleverly.longitudinal import LTMLE


def attempt(label, func):
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        try:
            print(f"[{label}] OK {func()}")
        except Exception as exc:  # noqa: BLE001
            tb = traceback.format_exc().strip().splitlines()
            print(f"[{label}] {type(exc).__name__}: {str(exc)[:240]} | {tb[-3].strip()[:120]}")
    names = sorted({w.category.__name__ for w in caught if "Future" not in w.category.__name__ and "Deprecation" not in w.category.__name__})
    if names:
        print(f"    warnings: {names}")


def law(n=800, seed=0, arms=2):
    rng = np.random.default_rng(seed)
    w = rng.normal(size=(n, 3))
    if arms == 2:
        a = rng.binomial(1, 1 / (1 + np.exp(-0.5 * w[:, 0])))
    else:
        a = rng.integers(0, arms, n)
    y = rng.binomial(1, 1 / (1 + np.exp(-(w[:, 0] + 0.4 * a))))
    return pd.DataFrame({"W1": w[:, 0], "W2": w[:, 1], "W3": w[:, 2], "A": a, "Y": y, "team": rng.integers(0, 50, n)})


def numbers(result_set):
    r = result_set.single() if hasattr(result_set, "single") else result_set
    est = r.estimates
    return {k: float(v.psi) for k, v in est.items()}, r


def keep_check(make):
    frame = law()
    off, _ = numbers(make(False).fit(frame, outcome="Y", treatment="A"))
    on, r = numbers(make(True).fit(frame, outcome="Y", treatment="A"))
    keys = sorted({(k.nuisance, k.round) if hasattr(k, "round") else k.nuisance for k in r.fitted_learners})
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "r.cleverly")
        r.save(path)
        back = cleverly.load(path)
        same_keys = sorted(map(str, back.fitted_learners)) == sorted(map(str, r.fitted_learners))
    return f"equal={off == on} n_keys={len(list(r.fitted_learners))} kinds={keys[:6]} roundtrip_keys_equal={same_keys}"


if __name__ == "__main__":
    lr = dict(outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression())
    # A. keep_learners
    attempt("A keep DRTMLE", lambda: keep_check(lambda k: DRTMLE(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(), estimands=("ate",), n_folds=3, random_state=1, keep_learners=k)))
    attempt("A keep AdaptiveIPTW", lambda: keep_check(lambda k: AdaptiveIPTW(**lr, n_folds=3, random_state=1, keep_learners=k)))
    attempt("A keep CTMLE refused", lambda: CTMLE(**lr, random_state=1, keep_learners=True).fit(law(), outcome="Y", treatment="A"))
    lf, _ = make_longitudinal(n=1500, seed=0)
    cols = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"], time_varying=[[], ["L2"]], censoring=["C1", "C2"])

    def ltmle(keep):
        return LTMLE({"always": 1, "never": 0}, reference="never", outcome_learner=GLM(), treatment_learner=LogisticRegression(), n_folds=3, random_state=1, keep_learners=keep).fit(lf, **cols)

    def ltmle_keep():
        off = {k: float(v.psi) for k, v in ltmle(False).estimates.items()}
        r = ltmle(True)
        on = {k: float(v.psi) for k, v in r.estimates.items()}
        kinds = sorted({k.nuisance for k in r.fitted_learners})
        return f"equal={off == on} kinds={kinds}"

    attempt("A keep LTMLE", ltmle_keep)

    # B. Deep seeding
    pipe = make_pipeline(StandardScaler(), RandomForestClassifier(n_estimators=10))
    attempt("B pipeline step seeded", lambda: seed_unset(pipe, 7).get_params()["randomforestclassifier__random_state"])
    attempt("B explicit seed kept", lambda: seed_unset(RandomForestClassifier(random_state=3), 7).random_state)
    attempt("B caller object untouched", lambda: (seed_unset(pipe, 7), pipe.get_params()["randomforestclassifier__random_state"])[1])

    def global_seed_free():
        frame = law()
        out = []
        for g in (1, 2):
            np.random.seed(g)
            r = TMLE(outcome_learner=RandomForestClassifier(n_estimators=20), treatment_learner=make_pipeline(StandardScaler(), RandomForestClassifier(n_estimators=20)), n_folds=3, random_state=5).fit(frame, outcome="Y", treatment="A").single()
            out.append(r.estimates["ate"].psi)
        return f"psi under two global seeds: {out[0]!r} {out[1]!r} equal={out[0] == out[1]}"

    attempt("B global seed does not move a seeded fit", global_seed_free)

    # C. Ungrouped resampling under clusters
    frame = law()
    for name, learner in [
        ("GridSearchCV", GridSearchCV(LogisticRegression(), {"C": [0.1, 1.0]}, cv=3)),
        ("HGB early_stopping=True", HistGradientBoostingClassifier(early_stopping=True, max_iter=30)),
        ("LightGBM", LGBMClassifier(n_estimators=30, verbose=-1)),
    ]:
        def clustered(learner=learner):
            r = TMLE(outcome_learner=learner, treatment_learner=LogisticRegression(), n_folds=3, random_state=1).fit(frame, outcome="Y", treatment="A", id="team").single()
            return f"psi={r.estimates['ate'].psi:.4f} n_fit_warnings={len(r.fit_warnings)}"

        attempt(f"C clustered {name}", clustered)

    # D. Untasked SuperLearner in classification roles
    untasked = lambda: SuperLearner(library=[("lr", LogisticRegression()), ("rf", RandomForestClassifier(n_estimators=20, random_state=0))], n_folds=3)  # noqa: E731
    attempt("D 3-arm point treatment", lambda: {k: round(float(v.psi), 4) for k, v in TMLE(outcome_learner=LogisticRegression(), treatment_learner=untasked(), n_folds=3, random_state=1).fit(law(arms=3), outcome="Y", treatment="A").single().estimates.items()})
    attempt("D LTMLE treatment+censoring", lambda: {k: round(float(v.psi), 4) for k, v in LTMLE({"always": 1, "never": 0}, reference="never", outcome_learner=GLM(), treatment_learner=untasked(), censoring_learner=untasked(), n_folds=3, random_state=1).fit(lf, **cols).estimates.items()})
