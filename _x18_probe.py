"""X18 part (j) probe: discrete C-TMLE with one full candidate against TMLE.

Run from the worktree root with the worktree venv:
    .venv/Scripts/python.exe C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x18_probe.py
"""

from __future__ import annotations

import sys
import traceback

import numpy as np

sys.path.insert(0, ".")

import cleverly
from cleverly.datasets import (
    make_binary_outcome,
    make_linear_ate,
    make_missing_outcome,
    make_multi_arm,
)
from cleverly.estimators import CTMLE, TMLE
from tests.conftest import FAST_KWARGS, mean_one_weights

assert "cleverly-tmle-beta-x18" in cleverly.__file__, cleverly.__file__

# Patch the status so the probe can compare the inferential outputs too.
CTMLE._inference_status = TMLE._inference_status  # type: ignore[method-assign]

TOL = 1e-12


def compare(name, frame, fit_kwargs, est_kwargs, full, ctmle_extra=None):
    ctmle_extra = ctmle_extra or {}
    try:
        c = CTMLE(
            **{**FAST_KWARGS, **est_kwargs, "strategy": "discrete", "candidates": [full]},
            **ctmle_extra,
        ).fit(frame, **fit_kwargs).single()
        t = TMLE(**{**FAST_KWARGS, **est_kwargs}).fit(frame, **fit_kwargs).single()
    except Exception as exc:  # noqa: BLE001
        print(f"[{name}] FIT ERROR: {type(exc).__name__}: {exc}")
        traceback.print_exc(limit=2)
        return
    worst = 0.0
    problems = []
    for alias in t.estimates:
        ce, te = c[alias], t[alias]
        pairs = [
            ("psi", ce.psi, te.psi),
            ("plugin_se_vs_se", ce.plugin_std_error, te.std_error),
            ("se", ce.std_error, te.std_error),
            ("ci_lo", ce.ci[0], te.ci[0]),
            ("ci_hi", ce.ci[1], te.ci[1]),
            ("p", ce.pvalue, te.pvalue),
        ]
        for label, a, b in pairs:
            d = abs(float(a) - float(b))
            worst = max(worst, d)
            if not d <= TOL:
                problems.append(f"{alias}.{label} diff={d:.3g}")
        d = float(np.max(np.abs(np.asarray(ce.influence_curve) - np.asarray(te.influence_curve))))
        worst = max(worst, d)
        if not d <= TOL:
            problems.append(f"{alias}.ic diff={d:.3g}")
    if (c.simultaneous is None) != (t.simultaneous is None):
        problems.append("band presence differs")
    elif t.simultaneous is not None:
        for alias, (lo, hi) in t.simultaneous.bands.items():
            clo, chi = c.simultaneous.bands[alias]
            d = max(abs(lo - clo), abs(hi - chi))
            worst = max(worst, d)
            if not d <= TOL:
                problems.append(f"band {alias} diff={d:.3g}")
    if (c.bootstrap is None) != (t.bootstrap is None):
        problems.append("bootstrap presence differs")
    elif t.bootstrap is not None:
        for alias, draws in t.bootstrap.draws.items():
            d = float(np.max(np.abs(np.asarray(c.bootstrap.draws[alias]) - np.asarray(draws))))
            worst = max(worst, d)
            if not d <= TOL:
                problems.append(f"boot {alias} diff={d:.3g}")
    status = "IDENTICAL" if not problems else "DIFFERS"
    print(f"[{name}] {status} worst={worst:.3g} band={t.simultaneous is not None} "
          f"{'; '.join(problems[:6])}")


lin, _ = make_linear_ate(n=400, seed=21)
full4 = ("W1", "W2", "W3", "W4")
base_fit = {"outcome": "Y", "treatment": "A"}
insample = {"cross_fit": False}

compare("in-sample ate", lin, base_fit, {**insample, "estimands": ("ate",)}, full4)
compare("in-sample permuted order", lin, base_fit, {**insample, "estimands": ("ate",)},
        ("W4", "W2", "W3", "W1"))
for est in ("ey", "ate"):
    compare(f"in-sample {est} ctmle_estimand", lin, base_fit,
            {**insample, "estimands": (est,)}, full4, {"ctmle_estimand": est})
compare("in-sample ate+ey simultaneous", lin, base_fit,
        {**insample, "estimands": ("ate", "ey"), "simultaneous": True, "random_state": 3},
        full4)
compare("cross_fit=True", lin, base_fit,
        {"cross_fit": True, "n_folds": 3, "estimands": ("ate",), "random_state": 5}, full4)
lin_w = lin.copy()
lin_w["w"] = np.asarray(mean_one_weights(len(lin)))
compare("fixed weights", lin_w, {**base_fit, "weights": "w"},
        {**insample, "estimands": ("ate",)}, full4)
compare("target_weights", lin_w, {**base_fit, "weights": "w"},
        {**insample, "estimands": ("ate",), "target_weights": True}, full4)
compare("screen_treatment", lin, base_fit,
        {**insample, "estimands": ("ate",), "screen_treatment": True}, full4)
compare("repeats=3", lin, base_fit,
        {"cross_fit": True, "n_folds": 3, "estimands": ("ate",), "repeats": 3,
         "random_state": 5, "simultaneous": False}, full4)
compare("n_bootstrap=4", lin, base_fit,
        {**insample, "estimands": ("ate",), "n_bootstrap": 4, "random_state": 7}, full4)

binf, _ = make_binary_outcome(n=500, seed=4)
full3 = ("W1", "W2", "W3")
for est in ("rr", "or", "ate", "ey"):
    compare(f"binary {est}", binf, base_fit, {**insample, "estimands": (est,)}, full3,
            {"ctmle_estimand": est})
compare("binary ate+rr+or band", binf, base_fit,
        {**insample, "estimands": ("ate", "rr", "or"), "random_state": 3}, full3)

multi, _ = make_multi_arm(n=600, seed=2)
compare("multi-arm ate", multi, base_fit,
        {**insample, "estimands": ("ate",), "reference": "low"}, full3)
compare("multi-arm ey", multi, base_fit, {**insample, "estimands": ("ey",)}, full3,
        {"ctmle_estimand": "ey"})
compare("multi-arm cross-fit", multi, base_fit,
        {"cross_fit": True, "n_folds": 3, "estimands": ("ate",), "reference": "low",
         "random_state": 5}, full3)

miss, _ = make_missing_outcome(n=600, seed=3)
miss.loc[miss["Delta"] == 0, "Y"] = np.nan
compare("delta= in-sample", miss, {**base_fit, "delta": "Delta"},
        {**insample, "estimands": ("ate",)}, full3)
compare("delta= cross-fit", miss, {**base_fit, "delta": "Delta"},
        {"cross_fit": True, "n_folds": 3, "estimands": ("ate",), "random_state": 5}, full3)
