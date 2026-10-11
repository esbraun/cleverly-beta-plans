"""Post-run review probe 1: where does B's cross-fitted three-arm excess come from?

Counts, per 5-fold fit, the held-out rows a saturated cell learner predicts from an unseen
training cell (the learner's ``default_``) or from a training cell of fewer than 5 rows, and
pairs the in-sample and 5-fold reported SE on the same draw.  Fresh seeds 9,300,000+.
"""

from __future__ import annotations

import sys
import time
import warnings

import numpy as np

sys.path.insert(0, r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13")

from tests.studies import point_survival_common as common  # noqa: E402
from tests.studies import point_survival_properties as base  # noqa: E402

LABEL = "three_arm_t3"
BOUND = base.EFFICIENCY_SD[LABEL]
N = 2000
COUNTS = {"rows": 0, "unseen": 0, "small": 0}

_means_predict = common.CellMeans.predict
_probs_predict = common.CellProbabilities.predict_proba


def _sizes(model, X):  # type: ignore[no-untyped-def]
    matrix = np.round(np.asarray(X, dtype=float), 9)
    return matrix


def means_predict(self, X):  # type: ignore[no-untyped-def]
    matrix = np.round(np.asarray(X, dtype=float), 9)
    lookup = {tuple(key): row for row, key in enumerate(self.keys_)}
    rows = [lookup.get(tuple(r)) for r in matrix]
    COUNTS["rows"] += len(rows)
    COUNTS["unseen"] += sum(r is None for r in rows)
    sizes = getattr(self, "sizes_", None)
    if sizes is not None:
        COUNTS["small"] += sum(r is not None and sizes[r] < 5 for r in rows)
    return _means_predict(self, X)


_means_fit = common.CellMeans.fit


def means_fit(self, X, y, sample_weight=None):  # type: ignore[no-untyped-def]
    out = _means_fit(self, X, y, sample_weight)
    matrix = np.round(np.asarray(X, dtype=float), 9)
    _, inverse = np.unique(matrix, axis=0, return_inverse=True)
    self.sizes_ = np.bincount(inverse.reshape(-1), minlength=self.keys_.shape[0])
    return out


common.CellMeans.predict = means_predict
common.CellMeans.fit = means_fit


def one(seed: int, folds: int) -> tuple[float, float]:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        frame = base.draw(LABEL, N, seed)
        estimate = base.estimate_of(base.fit_label(LABEL, frame, n_folds=folds), LABEL)
    return float(estimate.psi), float(estimate.std_error) * np.sqrt(N) / BOUND


start = time.time()
pairs = []
for r in range(int(sys.argv[1]) if len(sys.argv) > 1 else 30):
    seed = 9_300_000 + r
    COUNTS.update(rows=0, unseen=0, small=0)
    _, in_sample = one(seed, 1)
    COUNTS.update(rows=0, unseen=0, small=0)
    _, crossfit = one(seed, 5)
    pairs.append((in_sample, crossfit, COUNTS["unseen"] / COUNTS["rows"], COUNTS["small"] / COUNTS["rows"]))
    print(f"seed {seed}: in-sample {in_sample:.4f} 5-fold {crossfit:.4f} "
          f"unseen share {pairs[-1][2]:.4f} small-cell share {pairs[-1][3]:.4f}", flush=True)
p = np.array(pairs)
print(f"mean in-sample {p[:, 0].mean():.4f}  mean 5-fold {p[:, 1].mean():.4f}  "
      f"median paired ratio {np.median(p[:, 1] / p[:, 0]):.4f}  "
      f"mean unseen {p[:, 2].mean():.4f}  mean small {p[:, 3].mean():.4f}  "
      f"corr(ratio, unseen) {np.corrcoef(p[:, 1] / p[:, 0], p[:, 2])[0, 1]:.3f}  "
      f"elapsed {time.time() - start:.0f}s")
