"""Compute the S2 efficiency bounds once, to pin in the properties module. Not committed."""

import sys
import time
from functools import partial

import numpy as np

sys.path.insert(0, "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x12")
sys.path.insert(0, "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x12/src")

import tests.discrete_law_longitudinal_mtp as vlaw  # noqa: E402
import tests.discrete_law_longitudinal_policy as policy  # noqa: E402
import tests.discrete_law_survival as survival  # noqa: E402
import tests.studies.longitudinal_mtp_common as c  # noqa: E402

start = time.time()
draws = {label: c.continuous_eif_draws(label) for label in ("natural", "up", "up at 2")}
up = float(np.std(draws["up"] - draws["natural"]))
randomized = float(np.std(0.5 * (draws["up at 2"] - draws["natural"])))
dose = {"natural": 0.0, "up at 2": 0.5, "up": 1.0}
weight = {"natural": 1.0, "up at 2": 2.0, "up": 1.5}
cells = ("natural", "up at 2", "up")
design = np.array([[1.0, dose[label]] for label in cells])
weights = np.array([weight[label] for label in cells])
mapping = np.linalg.solve(design.T @ (weights[:, None] * design), design.T * weights)
msm = float(np.std(sum(mapping[1, j] * draws[label] for j, label in enumerate(cells))))
vector = float(
    np.sqrt(
        np.sum(
            vlaw.PROBS
            * (vlaw.eif("ey_regimen[vector]") - vlaw.eif("ey_regimen[natural]")) ** 2
        )
    )
)
function = partial(vlaw.functional_mtp_survival, horizon=2)
survival_sd = float(np.sqrt(np.sum(survival.PROBS * policy.eif(function, survival.PROBS) ** 2)))
categorical = c.finite_contrast_sd(
    c.CATEGORICAL_LAW, c.CATEGORICAL_PLANS["minus one"], c.CATEGORICAL_PLANS["natural"]
)
print(
    {
        "up": up,
        "classifier_route": up,
        "randomized_mtp": randomized,
        "msm_mtp": msm,
        "vector_node": vector,
        "survival_mtp_h2": survival_sd,
        "categorical_mtp": categorical,
        "msm_mapping": mapping.tolist(),
        "mean_eif_up": float(np.mean(draws["up"])),
        "seconds": time.time() - start,
    }
)
