"""X164 findings review q01: options the bootstrap fast path might silently ignore.

Run from the cleverly-tmle root: ``.venv/bin/python <plans>/rows/X164/probes/q01_fast_path_options.py``.
Modeled on p01: captures the frequency replicate of an in-sample fit with known mechanisms and
compares ``rep(index)`` with ``model._bootstrap_estimates(result.data.subset(index))`` on a few
resamples.  Each option row says whether the fast path was taken and the worst gap.
"""
from __future__ import annotations

import sys
import warnings

import numpy as np
from sklearn.linear_model import LinearRegression

sys.path.insert(0, ".")
from cleverly.learners import GLM  # noqa: E402
from cleverly.longitudinal import LTMLE, SDR  # noqa: E402
from cleverly.longitudinal import estimator as E  # noqa: E402
from tests import discrete_law_longitudinal_horizon as law_  # noqa: E402
from tests import longitudinal_horizon_plans as plans_  # noqa: E402

K, M, N = 3, 2, 1200
PLANS = ("low", "high", "switch", "respond", "mix")


def frame(continuous=False):
    f = law_.draw(K, M, N, 11, law_.L_R)
    if continuous:
        rng = np.random.default_rng(5)
        f["Y"] = f["Y"] * 2.0 + 0.5 * f["W"] + rng.normal(0, 0.5, len(f))
    return f


def fit(name, settings, continuous=False):
    cls = {"LTMLE": LTMLE, "SDR": SDR}[name]
    captured = {}
    original = E._SequentialEstimator._frequency_replicate

    def spy(self, *a, **k):
        captured["r"] = original(self, *a, **k)
        return captured["r"]

    E._SequentialEstimator._frequency_replicate = spy
    try:
        kw = dict(reference="low", g_bounds=(1e-8, 1.0), random_state=7, n_folds=1,
                  n_bootstrap=2, outcome_learner=GLM() if not continuous else LinearRegression(),
                  pseudo_learner=GLM() if name == "LTMLE" else LinearRegression())
        kw.update(settings)
        model = cls(plans_.regimens(PLANS, K, M), **kw)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            result = model.fit(frame(continuous), **law_.roles(K, M),
                               **law_.probability_columns(K, M))
    finally:
        E._SequentialEstimator._frequency_replicate = original
    return model, result, captured.get("r")


def gap(model, result, rep, draws=3):
    rng = np.random.default_rng(3)
    worst = 0.0
    for _ in range(draws):
        index = rng.integers(0, result.data.n, result.data.n)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            try:
                slow = model._bootstrap_estimates(result.data.subset(index))
            except Exception as exc:  # noqa: BLE001
                slow = type(exc).__name__
            try:
                fast = rep(index)
            except Exception as exc:  # noqa: BLE001
                fast = type(exc).__name__
        if isinstance(slow, str) or isinstance(fast, str):
            print("   draw: refit", slow if isinstance(slow, str) else "ok",
                  "fast", fast if isinstance(fast, str) else "ok")
            continue
        for k in slow:
            worst = max(worst, abs(slow[k][0] - fast[k][0]), abs(slow[k][1] - fast[k][1]))
    return worst


CASES = [
    ("SDR", "control", {}, False),
    ("SDR", "g_bounds=(0.15,1)", {"g_bounds": (0.15, 1.0)}, False),
    ("SDR", "g_bounds=(1e-8,0.3)", {"g_bounds": (1e-8, 0.3)}, False),
    ("SDR", "continuous, q_bounds=(-3,6)", {"q_bounds": (-3.0, 6.0)}, True),
    ("SDR", "continuous, no q_bounds", {}, True),
    ("LTMLE", "control", {}, False),
    ("LTMLE", "g_bounds=(0.15,1)", {"g_bounds": (0.15, 1.0)}, False),
    ("LTMLE", "continuous, q_bounds=(-3,6)", {"q_bounds": (-3.0, 6.0)}, True),
    ("LTMLE", "stopping=scaled_var", {"stopping": "scaled_var"}, False),
    ("LTMLE", "stopping=sample_size", {"stopping": "sample_size"}, False),
    ("LTMLE", "step_bound=1e-4", {"step_bound": 1e-4}, False),
    ("LTMLE", "step_bound=1e-4,step_search=False", {"step_bound": 1e-4, "step_search": False}, False),
    ("LTMLE", "step_bound=1e-4,iterate=best", {"step_bound": 1e-4, "iterate": "best"}, False),
    ("LTMLE", "alpha=0.9", {"alpha": 0.9}, False),
    ("LTMLE", "step_bound=0.02", {"step_bound": 0.02}, False),
    ("LTMLE", "step_search=False", {"step_search": False}, False),
    ("LTMLE", "iterate=best", {"iterate": "best"}, False),
    ("LTMLE", "max_iter=1", {"max_iter": 1}, False),
]

only = sys.argv[1:] or None
for name, label, settings, cont in CASES:
    if only and not any(o in f"{name} {label}" for o in only):
        continue
    try:
        model, result, rep = fit(name, settings, cont)
    except Exception as exc:  # noqa: BLE001
        print(f"{name:5s} {label:30s} fit raised {type(exc).__name__}: {str(exc)[:160]}")
        continue
    if rep is None:
        print(f"{name:5s} {label:30s} fast path not taken")
        continue
    print(f"{name:5s} {label:30s} max |fast - refit| = {gap(model, result, rep):.3e}", flush=True)
