"""X164 p01: the frequency-weighted bootstrap fast path against the materialized refit.

Run from the cleverly-tmle root: ``.venv/bin/python <plans>/rows/X164/probes/p01_fast_bootstrap.py``.
Compares each bootstrap replicate's estimate and SE on the fast path with the refit of the same
resample, under settings the fast path's eligibility does not exclude: ``ratio_trim``,
``markov_order``, and the default (control).  Uses the law and plans of
``tests/unit/test_bootstrap_fast_path.py``.
"""
from __future__ import annotations

import sys
import warnings

import numpy as np
from sklearn.linear_model import LinearRegression

sys.path.insert(0, ".")
from cleverly.inference.bootstrap import _bootstrap_draw  # noqa: E402
from cleverly.learners import GLM  # noqa: E402
from cleverly.longitudinal import LTMLE, SDR  # noqa: E402
from cleverly.longitudinal import estimator as E  # noqa: E402
from tests import discrete_law_longitudinal_horizon as law_  # noqa: E402
from tests import longitudinal_horizon_plans as plans_  # noqa: E402

K, M, N = 3, 2, 1200
PLANS = ("low", "high", "switch", "respond", "mix")


def fit(name, fit_kw=None, **settings):
    cls = {"LTMLE": LTMLE, "SDR": SDR}[name]
    captured = {}
    original = E._SequentialEstimator._frequency_replicate

    def spy(self, *a, **k):
        captured["r"] = original(self, *a, **k)
        return captured["r"]

    E._SequentialEstimator._frequency_replicate = spy
    try:
        model = cls(plans_.regimens(PLANS, K, M), reference="low", g_bounds=(1e-8, 1.0),
                    random_state=7, n_folds=1, n_bootstrap=2, outcome_learner=GLM(),
                    pseudo_learner=GLM() if name == "LTMLE" else LinearRegression(), **settings)
        frame = law_.draw(K, M, N, 11, law_.L_R)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            fit_kw = dict(fit_kw or {})
            markov = fit_kw.pop("markov_order", None)
            if markov is not None:
                from cleverly.longitudinal.data import LongitudinalData
                data = LongitudinalData.from_frame(
                    frame, **law_.roles(K, M), **law_.probability_columns(K, M)
                ).with_markov_order(markov)
                result = model.fit(data)
            else:
                result = model.fit(frame, **law_.roles(K, M), **law_.probability_columns(K, M),
                                   **fit_kw)
    finally:
        E._SequentialEstimator._frequency_replicate = original
    return model, result, captured.get("r")


def gap(model, result, rep, draws=4):
    rng = np.random.default_rng(3)
    worst = 0.0
    for _ in range(draws):
        index = rng.integers(0, result.data.n, result.data.n)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            slow = model._bootstrap_estimates(result.data.subset(index))
            fast = rep(index)
        for k in slow:
            worst = max(worst, abs(slow[k][0] - fast[k][0]), abs(slow[k][1] - fast[k][1]))
    return worst


for name in ("SDR", "LTMLE"):
    for label, settings in (("control", {}), ("ratio_trim=0.9", {"ratio_trim": 0.9}),
                            ("markov_order=1", {"fit_kw": {"markov_order": 1}})):
        try:
            model, result, rep = fit(name, **settings)
        except Exception as exc:  # noqa: BLE001
            print(name, label, "fit raised", type(exc).__name__, str(exc)[:200])
            continue
        if rep is None:
            print(name, label, "fast path not taken")
            continue
        print(name, label, "max |fast - refit| over 4 draws:", f"{gap(model, result, rep):.3e}")


# The reported interval: the same fit with the fast path on and switched off.
def reported(name, fast, **settings):
    original = E._SequentialEstimator._frequency_replicate
    if not fast:
        E._SequentialEstimator._frequency_replicate = lambda self, *a, **k: None
    try:
        model = {"LTMLE": LTMLE, "SDR": SDR}[name](
            plans_.regimens(PLANS, K, M), reference="low", g_bounds=(1e-8, 1.0), random_state=7,
            n_folds=1, n_bootstrap=60, outcome_learner=GLM(),
            pseudo_learner=GLM() if name == "LTMLE" else LinearRegression(), **settings)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            r = model.fit(law_.draw(K, M, N, 11, law_.L_R), **law_.roles(K, M),
                          **law_.probability_columns(K, M))
    finally:
        E._SequentialEstimator._frequency_replicate = original
    return r


for name in ("SDR",):
    a = reported(name, True, ratio_trim=0.9)
    b = reported(name, False, ratio_trim=0.9)
    fa = a.to_frame(); fb = b.to_frame()
    cols = [c for c in fa.columns if "boot" in c or c in ("estimand", "psi")]
    print(name, "ratio_trim=0.9, n_bootstrap=60: fast path"); print(fa[cols].head(6).to_string())
    print(name, "materialized refit"); print(fb[cols].head(6).to_string())
