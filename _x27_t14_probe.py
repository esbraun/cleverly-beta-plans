"""T14 measurement: |beta_cf - beta_in| / SE on seeds 0-4 at n = 20,000 (discrete law, CellMeans)."""

import sys
import time

import numpy as np

WT = "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x27"
sys.path[:0] = [WT, WT + "/src"]
from cleverly.longitudinal import LTMLE  # noqa: E402
from tests import discrete_law_longitudinal as law  # noqa: E402
from tests.studies import longitudinal_msm_properties as props  # noqa: E402
from tests.studies.canonical_longitudinal_msm import G_BOUNDS, declared_msm  # noqa: E402


def fit(frame, n_folds):
    return LTMLE(
        props.REGIMENS,
        msm=declared_msm(props.DURATION, props.PROJECTION_WEIGHT),
        outcome_learner=law.CellMeans(),
        pseudo_learner=law.CellMeans(),
        treatment_learner=law.CellMeans(),
        censoring_learner=law.CellMeans(),
        n_folds=n_folds,
        g_bounds=G_BOUNDS,
        simultaneous=False,
        max_iter=100,
        tol=1e-10,
        random_state=0,
    ).fit(frame, **props.COLUMNS)


for seed in range(5):
    frame = props.sample(law.PROBS, 20_000, seed)
    t0 = time.time()
    inside = fit(frame, 1)
    crossed = fit(frame, 5)
    ratios = []
    for name in props.NAMES.values():
        ratios.append(abs(crossed[name].psi - inside[name].psi) / inside[name].std_error)
    print(seed, [f"{r:.4f}" for r in ratios], f"{time.time() - t0:.1f}s")
