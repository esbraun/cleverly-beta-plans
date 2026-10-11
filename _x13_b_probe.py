"""Diagnose B's three_arm_t3 efficiency red: does the reported-SE excess shrink with n and folds?

Fresh seeds (a probe stream disjoint from the study's), the study's own fit and bound.
"""

from __future__ import annotations

import sys
import warnings

import numpy as np

sys.path.insert(0, r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13")

from joblib import Parallel, delayed  # noqa: E402

from tests.studies import point_survival_properties as base  # noqa: E402

LABEL = "three_arm_t3"
BOUND = base.EFFICIENCY_SD[LABEL]
TRUTH = base.TRUTHS[LABEL][base.ESTIMAND[LABEL]]


def one(n: int, folds: int, seed: int) -> tuple[float, float]:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        frame = base.draw(LABEL, n, seed)
        estimate = base.estimate_of(base.fit_label(LABEL, frame, n_folds=folds), LABEL)
    return float(estimate.psi), float(estimate.std_error)


DESIGNS = [(2000, 1, 60), (2000, 5, 60), (2000, 10, 60), (8000, 5, 40), (8000, 1, 20)]
jobs = [(n, k, 9_100_000 + 1000 * i + r) for i, (n, k, reps) in enumerate(DESIGNS) for r in range(reps)]
out = Parallel(n_jobs=12, batch_size=1)(delayed(one)(*job) for job in jobs)
for n, k, reps in DESIGNS:
    rows = [o for job, o in zip(jobs, out, strict=True) if job[0] == n and job[1] == k]
    se = np.array([r[1] for r in rows])
    psi = np.array([r[0] for r in rows])
    ratio = se * np.sqrt(n) / BOUND
    print(
        f"n={n} folds={k} reps={len(rows)}: reported/bound mean {ratio.mean():.4f} "
        f"(sd of mean {ratio.std(ddof=1) / np.sqrt(len(rows)):.4f}); "
        f"empirical sd*sqrt(n)/bound {psi.std(ddof=1) * np.sqrt(n) / BOUND:.3f}; "
        f"bias {psi.mean() - TRUTH:+.4f}",
        flush=True,
    )
