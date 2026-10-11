"""Inspect the failing IRLS fit of study A, competing replicate 189."""

from __future__ import annotations

import math
import sys
import warnings

import numpy as np
from scipy.special import expit

sys.path.insert(0, r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13")

from tests.studies import canonical_point_survival as study  # noqa: E402
from tests.studies import fractional_glm  # noqa: E402

CAPTURED: list[tuple[np.ndarray, np.ndarray, np.ndarray]] = []
real_fit = fractional_glm.QuasiBinomialGLM.fit


def spy(self, X, y, sample_weight=None):  # type: ignore[no-untyped-def]
    try:
        return real_fit(self, X, y, sample_weight)
    except RuntimeError:
        CAPTURED.append(
            (
                np.asarray(X, float),
                np.asarray(y, float),
                np.ones(len(y)) if sample_weight is None else np.asarray(sample_weight, float),
            )
        )
        raise


fractional_glm.QuasiBinomialGLM.fit = spy
replicate = int(sys.argv[1]) if len(sys.argv) > 1 else 189
frame, _ = study.draw_scenario("competing", study.STUDY.n, replicate)
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    try:
        study.fit("competing", frame)
    except RuntimeError as error:
        print("raised:", error)

X, y, w = CAPTURED[-1]
print("rows", len(y), "design cols", X.shape[1], "target unique", np.unique(y)[:10], "n>0", int((y > 0).sum()))
print("weights unique", np.unique(w)[:5], "col sd", X.std(axis=0))
design = np.column_stack([np.ones(len(X)), X])
mean = float(np.average(y, weights=w))
coef = np.zeros(design.shape[1])
coef[0] = math.log(np.clip(mean, 1e-8, 1 - 1e-8) / np.clip(1 - mean, 1e-8, 1.0))
for it in range(120):
    fitted = expit(design @ coef)
    var = np.clip(fitted * (1 - fitted), 1e-10, None)
    working = design @ coef + (y - fitted) / var
    rw = np.sqrt(w * var)
    new = np.linalg.lstsq(design * rw[:, None], working * rw, rcond=None)[0]
    dev = -2 * np.sum(w * (y * np.log(np.clip(fitted, 1e-300, 1)) + (1 - y) * np.log(np.clip(1 - fitted, 1e-300, 1))))
    if it < 8 or it % 10 == 0 or it > 95:
        print(it, "maxstep", float(np.max(np.abs(new - coef))), "coef", np.round(new, 3), "dev", round(dev, 6))
    coef = new
# Positive cells by design pattern
for col in range(X.shape[1]):
    vals = np.unique(X[:, col])
    if vals.size <= 6:
        for v in vals:
            m = X[:, col] == v
            print(f"col {col}={v}: rows {int(m.sum())}, target sum {y[m].sum():.4f}")
