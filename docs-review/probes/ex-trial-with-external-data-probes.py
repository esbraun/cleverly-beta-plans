"""Probes behind docs-review/ex-trial-with-external-data.md.

Run from a cleverly-tmle checkout at origin/main (d30703e), with cleverly installed:

    python docs-review/probes/ex-trial-with-external-data-probes.py <path to cleverly-tmle>

Each section prints the numbers a finding quotes. Nothing here changes the repository.
"""

from __future__ import annotations

import contextlib
import io
import json
import sys
import warnings
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import LinearRegression, LogisticRegression

warnings.simplefilter("ignore")
repo = Path(sys.argv[1])
notebook = json.loads((repo / "docs/examples/trial-with-external-data.ipynb").read_text())
code = "\n\n".join("".join(c["source"]) for c in notebook["cells"] if c["cell_type"] == "code")
namespace: dict = {}
with contextlib.redirect_stdout(io.StringIO()):
    exec(code.replace("simulate(2_000_000, seed=99)", "simulate(200_000, seed=99)"), namespace)

from cleverly import (  # noqa: E402
    ATE,
    AdaptiveTMLEMethod,
    CausalStudy,
    CrossFitting,
    ModelSpec,
    PointTreatment,
    Runtime,
    TMLEMethod,
    TrialATE,
)
from cleverly.datasets import navigation_protocol  # noqa: E402

effect, fast = namespace["effect"], namespace["fast"]
borrowed, alone, frame = namespace["borrowed"], namespace["alone"], namespace["frame"]


def line(label: str, fit) -> None:
    low, high = fit.estimate.ci
    print(f"{label:34s} {fit.estimate.psi:.2f}  se {fit.estimate.std_error:.2f}  [{low:.2f}, {high:.2f}]")


print("== ETD-S2: does the records' offset move the unadjusted pooled gap? (2,000,000 rows)")


def population_gap(shift: bool) -> float:
    rng = np.random.default_rng(99)
    n = 2_000_000
    risk, age, use = rng.normal(size=n), rng.normal(size=n), rng.normal(size=n)
    pilot = rng.binomial(1, expit(-1.6 + 0.7 * risk))
    nav = np.where(pilot == 1, rng.binomial(1, 0.5, n), rng.binomial(1, expit(0.8 * risk)))
    offset = (3 + 2 * use) if shift else 0 * use
    y = 50 + (5 + 2 * risk) * nav + 3 * risk + 2 * age + (1 - pilot) * offset + rng.normal(0, 8, n)
    frame_ = pd.DataFrame({"nav": nav, "y": y})
    return float(frame_[frame_.nav == 1].y.mean() - frame_[frame_.nav == 0].y.mean())


print(f"pooled gap with the offset {population_gap(True):.3f}, without {population_gap(False):.3f}")

print("== ETD-S3: pilot alone, cross-fitted, continuous outcome")
pilot_study = CausalStudy(
    namespace["pilot"],
    design=PointTreatment(
        outcome="transition_score",
        treatment="transition_navigation",
        adjustment=namespace["covariates"],
    ),
)
try:
    pilot_study.identify(ATE()).estimate(
        method=TMLEMethod(models=fast, cross_fitting=CrossFitting(n_folds=5))
    )
except Exception as error:  # noqa: BLE001
    print(type(error).__name__, str(error)[:160])

print("== ETD-M1: protocol on a trial design")
protocol = navigation_protocol()
with_protocol = CausalStudy(frame, design=namespace["design"], protocol=protocol)
fit = with_protocol.identify(TrialATE(population="trial")).estimate(
    method=AdaptiveTMLEMethod(models=fast, runtime=Runtime(random_state=1))
)
print("fingerprint stored:", fit.provenance.protocol_fingerprint == protocol.fingerprint)
print("protocol printed by result.summary(detail='full'):", protocol.target_population[:30] in str(fit.summary(detail="full")))

print("== ETD-M2: assessment surface")
print("validate():", borrowed.validate())
print("assess():", borrowed.assess())
print("score_equations():", borrowed.diagnostics.score_equations())
print("corrections():", borrowed.diagnostics.corrections())
for fold in borrowed.diagnostics.nuisance_models().folds:
    print("fold", fold.fold, "bias columns:", fold.bias_columns)

print("== ETD-M4: plots that accept an adaptive fit")
import matplotlib  # noqa: E402

matplotlib.use("Agg")
import cleverly.plotting as plotting  # noqa: E402

for name in ("overlap", "forest", "influence", "balance", "calibration", "learners", "weights"):
    try:
        if name == "forest":
            plotting.forest(alone, borrowed, labels=["pilot alone", "with records"])
        else:
            getattr(plotting, name)(borrowed)
        print(name, "draws")
    except Exception as error:  # noqa: BLE001
        print(name, "refuses:", type(error).__name__)

print("== ETD-M5/M6/M8: options on the notebook's own data")
line("notebook fit (form cv)", borrowed)
line("force_arm=True", effect.estimate(method=AdaptiveTMLEMethod(models=fast, runtime=Runtime(random_state=1), force_arm=True)))
line("form='pooled'", effect.estimate(method=AdaptiveTMLEMethod(models=fast, runtime=Runtime(random_state=1), form="pooled")))
flexible = ModelSpec(
    outcome_learner=HistGradientBoostingRegressor(
        max_depth=3, max_iter=100, learning_rate=0.05, early_stopping=True, random_state=0
    ),
    treatment_learner=LogisticRegression(max_iter=1000),
)
line("boosted outcome learner", effect.estimate(method=AdaptiveTMLEMethod(models=flexible, runtime=Runtime(random_state=1))))
print("planned_fits:", effect.planned_fits(method=AdaptiveTMLEMethod(models=fast, runtime=Runtime(random_state=1))))
