"""Post-run review probe 2: what doubles the 5-fold SE on a tail draw of B's three-arm cell?

Fits the tail seeds of probe 1 in sample and at 5 folds, and reports, for the arm-2 regimen,
the smallest raw cumulative mechanism probability among arm-2 followers and the share of the
influence-curve variance carried by the largest five units.
"""

from __future__ import annotations

import sys
import warnings

import numpy as np

sys.path.insert(0, r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13")

from tests.studies import point_survival_properties as base  # noqa: E402

LABEL = "three_arm_t3"
N = 2000
for seed in (9_300_140, 9_300_124, 9_300_004, 9_300_001):
    frame = base.draw(LABEL, N, seed)
    for folds in (1, 5):
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            result = base.fit_label(LABEL, frame, n_folds=folds)
        estimate = base.estimate_of(result, LABEL)
        curve = np.asarray(estimate.influence_curve, dtype=float)
        share = np.sort(curve**2)[::-1][:5].sum() / (curve**2).sum()
        data = result.data if hasattr(result, "data") else None
        mins = {}
        for label in ("arm2", "arm0"):
            try:
                raw = result.diagnostics.support() if False else None
            except Exception:  # noqa: BLE001
                raw = None
            plan = next(p for p in result.plans if p.label == label) if hasattr(result, "plans") else None
            if plan is not None and data is not None:
                raw, _ = result.mechanism.cumulative_with_unbounded(data, plan, (0.0, 1.0))
                followed = plan.masks(data).following(3)
                mins[label] = float(raw[followed, 2].min())
        print(
            f"seed {seed} folds {folds}: se*sqrt(n)/bound "
            f"{estimate.std_error * np.sqrt(N) / base.EFFICIENCY_SD[LABEL]:.4f}; "
            f"top-5 share of IC variance {share:.3f}; max |IC| {np.abs(curve).max():.2f}; "
            f"min raw cumulative g among followers at t=3 {mins}",
            flush=True,
        )
