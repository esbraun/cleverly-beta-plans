"""X138 A1 acceptance witnesses' data (plan-a1.md rev 5, "Acceptance witnesses").

Shared by the engine-design dumps (``p09_engine_designs.py``) and the witness probe, so both use
the same data. Each entry: (data builder, route, route options, fit settings).

- ``ipsi``: harness ``longitudinal`` 10k x 20, 3 nodes, coded categoricals (p04's LTMLE law);
  route X157 IPSI (``IncrementalEffect`` over deltas 1, 2, 0.5, method ``ipsi``);
  ``threads_per_fit=None``, ``n_jobs=1``, OpenMP unset (the default-threads witness).
- ``ate``: 5k x 60, every covariate continuous (AR(1), rho 0.3), binary treatment
  ``A ~ Bernoulli(expit(0.4 (x1 - x2 + x3)))``, continuous outcome
  ``Y = s(x) + A + N(0, 1)`` with ``s`` linear in the first 8 columns plus ``0.3 x1 x2``;
  harness ``point_tmle`` route with ``q_bounds="law"``; ``threads_per_fit=1``, ``n_jobs=4``.
- ``survival``: the harness ``discrete_survival`` law at 8k x 15, 20 intervals, coded
  categoricals, event-hazard intercept -3.0 instead of -3.2 (about 5% per interval); route X168 (iterated mean); ``threads_per_fit=1``, ``n_jobs=1``.
- ``rare_survival``: the same law with the event-hazard intercept at -5.2 instead of -3.0
  (about 0.6% per interval: the rare-event witness); ``threads_per_fit=None``, ``n_jobs=4``,
  OpenMP unset.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
HARNESS = ROOT / "external-review" / "library-audit-2026-12-06"
if str(HARNESS) not in sys.path:
    sys.path.insert(0, str(HARNESS))

from harness import data as datamod  # noqa: E402
from harness.data import CovariateLayout, Truth, covariates, expit, propensity_index, signal  # noqa: E402


def _ipsi() -> tuple[pd.DataFrame, Any]:
    return datamod.make("longitudinal", n=10_000, p=20, nodes=3, categorical="codes",
                        n_truth=20_000)


def _ate() -> tuple[pd.DataFrame, Any]:
    n, p = 5_000, 60
    rng = np.random.default_rng(13_801)
    x = np.empty((n, p))
    x[:, 0] = rng.standard_normal(n)
    for j in range(1, p):
        x[:, j] = 0.3 * x[:, j - 1] + math.sqrt(1 - 0.09) * rng.standard_normal(n)
    a = (rng.random(n) < expit(0.4 * (x[:, 0] - x[:, 1] + x[:, 2]))).astype(np.int8)
    s = x[:, :8] @ np.linspace(0.6, -0.4, 8) + 0.3 * x[:, 0] * x[:, 1]
    y = s + a + rng.standard_normal(n)
    names = [f"x{j + 1:03d}" for j in range(p)]
    frame = pd.DataFrame(x, columns=names)
    frame["A"] = a
    frame["Y"] = y
    truth = Truth(law={"family": "x138_ate_continuous", "n": n, "p": p, "seed": 13_801},
                  values={"ate": 1.0}, mc_se={"ate": 0.0},
                  design={"outcome": "Y", "treatment": "A", "adjustment": names})
    return frame, truth


def _survival(intercept: float, seed: int) -> tuple[pd.DataFrame, Any]:
    n, p, intervals = 8_000, 15, 20
    layout = CovariateLayout(p)
    rng = np.random.default_rng(seed)
    frame = covariates(n, layout, rng, "codes")
    lo, hi, steep = datamod.OVERLAP["moderate"]
    a = rng.binomial(1, lo + (hi - lo) * expit(steep * propensity_index(frame))).astype(np.int8)
    s = signal(frame)
    time = np.full(n, intervals, dtype=np.int64)
    event = np.zeros(n, dtype=np.int8)
    open_ = np.ones(n, dtype=bool)
    ch = expit(-4.0 + 0.2 * frame["x002"].to_numpy())
    for t in range(1, intervals + 1):
        ev = open_ & (rng.random(n) < expit(intercept + 0.3 * s - 0.4 * a + 0.02 * t))
        time[ev] = t
        event[ev] = 1
        open_ &= ~ev
        cens = open_ & (rng.random(n) < ch)
        time[cens] = t
        open_ &= ~cens
    frame["A"] = a
    frame["T"] = time
    frame["E"] = event
    truth = Truth(law={"family": "x138_discrete_survival", "n": n, "p": p,
                       "intervals": intervals, "event_intercept": intercept, "seed": seed},
                  values={}, mc_se={},
                  design={"time": "T", "event": "E", "treatment": "A",
                          "baseline": layout.columns})
    return frame, truth


WITNESSES: dict[str, dict[str, Any]] = {
    "ipsi": {"data": _ipsi, "route": "external-review/library-audit-2026-12-06/evidence/X137/x157-evidence/ipsi_route.py:build", "options": {},
             "threads_per_fit": None, "n_jobs": 1},
    "ate": {"data": _ate, "route": "point_tmle", "options": {"q_bounds": "law"},
            "threads_per_fit": 1, "n_jobs": 4},
    "survival": {"data": lambda: _survival(-3.0, 13_802),
                 "route": "external-review/library-audit-2026-12-06/evidence/X168/probes/survival_route.py:build",
                 "options": {"model": "iterated_mean"}, "threads_per_fit": 1, "n_jobs": 1},
    "rare_survival": {"data": lambda: _survival(-5.2, 13_803),
                      "route": "external-review/library-audit-2026-12-06/evidence/X168/probes/survival_route.py:build",
                      "options": {"model": "iterated_mean"}, "threads_per_fit": None,
                      "n_jobs": 4},
}


def context(name: str, *, n_jobs: int | None = None) -> Any:
    """The witness's harness ``Context`` with the default library in every role."""
    from harness import learners as learnmod
    from harness import routes as routemod

    spec = WITNESSES[name]
    frame, truth = spec["data"]()
    truth_name = learnmod.register_truth(f"x138-{name}", frame, truth)
    learners = learnmod.learner_set("default", truth=truth_name, seed=0, instrumented=False)
    return routemod.Context(frame=frame, truth=truth, learners=learners,
                            options=dict(spec["options"]),
                            n_jobs=spec["n_jobs"] if n_jobs is None else n_jobs)


def workload(name: str, *, n_jobs: int | None = None) -> Any:
    from harness import routes as routemod

    return routemod.resolve(WITNESSES[name]["route"], str(ROOT))(context(name, n_jobs=n_jobs))
