"""Fit a cross-fitted continuous-time TMLE and dump every number; run under each source tree."""
import pickle
import sys
import warnings

import numpy as np
import pandas as pd

import cleverly
from cleverly.survival import ContinuousSurvivalTMLE, CoxHazard

print(cleverly.__file__, file=sys.stderr)
rng = np.random.default_rng(1)
n = 400
X3 = rng.normal(size=n)
X4 = rng.normal(size=n)
Z = rng.binomial(1, 1 / (1 + np.exp(-X3)))
h1 = np.exp(-1.5 + 0.5 * X3 - Z)
h2 = np.exp(-2.0 - 0.5 * X3 - 0.5 * Z + 0.3 * X4)
T = rng.exponential(1 / (h1 + h2))
cause = np.where(rng.uniform(size=n) < h1 / (h1 + h2), 1, 2)
C = rng.exponential(1 / 0.15, n)
frame = pd.DataFrame(
    {"time": np.minimum(T, C), "event": np.where(T <= C, cause, 0), "Z": Z, "X3": X3, "X4": X4}
)
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    fit = ContinuousSurvivalTMLE(
        [0.5, 1.0, 1.5],
        cross_fit=True,
        n_folds=3,
        hazard_library=[CoxHazard("main"), CoxHazard("strata")] if False else [CoxHazard("main")],
        censoring_library=[CoxHazard("main")],
        simultaneous=True,
        random_state=3,
        causes={1: "relapse", 2: "death"},
    ).fit(frame, time="time", event="event", treatment="Z", baseline=["X3", "X4"])
out = {
    name: (e.psi, e.influence_curve.tobytes(), e.ci, e.std_error, e.support.label, e.support.reason)
    for name, e in fit.items()
}
rec = fit.record
out["__record__"] = tuple(
    getattr(rec, k)
    for k in (
        "steps", "halvings", "converged", "cutoff", "standardized_score", "initial_psi",
        "bounded_share", "last_time_floor_share", "frozen_share", "off_grid_share", "grid_size",
    )
)
out["__band__"] = {k: tuple(v) for k, v in fit.simultaneous.bands.items()}
with open(sys.argv[1], "wb") as fh:
    pickle.dump(out, fh)
