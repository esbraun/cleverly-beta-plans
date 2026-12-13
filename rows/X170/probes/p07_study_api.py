"""X170 p07: study route agrees with the engine; a fit leaves global state alone (C7).

$PY p07_study_api.py
 a  CausalStudy(TimeToEvent(grid="continuous")).estimate(RegimeContrast) against
    ContinuousSurvivalTMLE on the same frame and random_state: risk ATEs and labels;
 b  numpy global RNG state, warnings filters, OMP/MKL env vars, logging level unchanged by a fit.
"""
import logging
import os
import time
import warnings

import numpy as np

from cleverly import CausalStudy, RegimeContrast, TimeToEvent
from cleverly.survival import ContinuousSurvivalTMLE
from law import draw

f = draw(1000, seed=3)
H = (0.5, 2.0)
np.random.seed(123)
rng_before = np.random.get_state()[1].copy()
filters_before = list(warnings.filters)
env_keys = ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"]
env_before = {k: os.environ.get(k) for k in env_keys}
log_before = logging.getLogger().level

t0 = time.time()
design = TimeToEvent(time="time", event="event", treatment="A", baseline=("x1", "x2"),
                     grid="continuous", causes={1: "c1", 2: "c2"})
study = CausalStudy(f, design=design).estimate(
    RegimeContrast({"treated": 1, "control": 0}, reference="control", horizons=H), random_state=0)
t_study = time.time() - t0
eng = ContinuousSurvivalTMLE(horizons=H, random_state=0).fit(
    f, time="time", event="event", treatment="A", baseline=["x1", "x2"])
print("study keys:", [k for k in study.keys()][:6] if hasattr(study, "keys") else type(study))
for t in H:
    s = study[f"ate_regimen[treated vs control, c1 @ t={t:g}]"]
    print(f"t={t} study psi={s.psi:.6f} se={s.std_error:.6f} label={s.support.label} ({t_study:.0f} s)")
print("engine frame:")
print(eng.to_frame()[["estimand", "psi", "std_err", "support"]].head(12).to_string())
print("rng unchanged:", np.array_equal(rng_before, np.random.get_state()[1]))
print("warnings filters unchanged:", filters_before == list(warnings.filters))
print("env unchanged:", env_before == {k: os.environ.get(k) for k in env_keys})
print("root log level unchanged:", log_before == logging.getLogger().level)
