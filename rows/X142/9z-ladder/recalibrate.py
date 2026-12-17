"""X142 9z recalibration grid (plan-9z.md section 3): traced peak against the guards' predictions.

For each cell, the fit runs once under ``tracemalloc`` with ``max_memory_bytes`` far above the
machine (so no guard refuses), while the guards' own counts are recorded as the fit computes
them:

- the continuous MSM (``TMLE``): ``TMLE._point_memory_prediction``'s ``PointPrediction``
  (``predicted``, the whole guard figure with its margin, and ``msm``, the MSM term);
- the curve (``DoseResponseTMLE``): the two phases ``_preflight_memory`` composes, from the same
  calls (``density_fit_memory``, ``node_memory`` and ``_concurrent_folds`` as
  ``cleverly.estimators.dose_response`` looks them up): ``max(k M, reading + 2 kept)``, times
  ``MARGIN`` where the module has it (Part D), and ``kept + node_memory``.

The traced peak is read above the traced memory when the fit starts (the frame is built
before), so it includes the prepared data, which the predictions do not: the ratio leans high.
Each cell records ``ratio = traced / predicted``. Plan acceptance: every cell under 1.0.

    PYTHONPATH=<cleverly src> python rows/X142/9z-ladder/recalibrate.py out.json [cell ...]

A rerun keeps the cells already in ``out.json``.
"""

from __future__ import annotations

import json
import math
import sys
import time
import tracemalloc
import warnings
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression

HUGE = 1 << 50


class DoseWeight:
    def __call__(self, dose, frame):  # type: ignore[no-untyped-def]
        return 1.0 + 0.1 * np.asarray(dose, dtype=float) ** 2 + 0.05 * np.abs(frame["W1"])


def frame(n: int, p: int, strata: int, binary: bool) -> pd.DataFrame:
    rng = np.random.default_rng(11)
    w = rng.normal(size=(n, p))
    v = rng.integers(0, strata, size=n)
    a = 0.5 * w[:, 0] + rng.normal(size=n)
    mean = 0.4 * a + 0.3 * w[:, :3].sum(axis=1) + 0.2 * v
    y = (
        rng.binomial(1, 1.0 / (1.0 + np.exp(-mean))).astype(float)
        if binary
        else mean + rng.normal(size=n)
    )
    out = pd.DataFrame(w, columns=[f"W{j}" for j in range(p)])
    out["V"], out["A"], out["Y"] = v, a, y
    return out


def _traced(run) -> tuple[int, float]:  # type: ignore[no-untyped-def]
    tracemalloc.start()
    start, _ = tracemalloc.get_traced_memory()
    t0 = time.perf_counter()
    try:
        run()
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    return peak - start, time.perf_counter() - t0


def msm_cell(n: int, bins: int | None, layout: str, strata: int, fold: bool, link: str,
             cross_fit: bool) -> dict[str, Any]:
    from cleverly.estimators import TMLE
    from cleverly.msm import MSM

    declared: dict[str, Any] = {}
    if layout == "modifier":
        declared["modifiers"] = ("W1",)
    elif layout == "weight function":
        declared.update(weights=DoseWeight(), weights_kind="known")
    if link == "logit":
        declared["link"] = "logit"
    binary = link == "logit"
    options: dict[str, Any] = {"cross_fit": cross_fit}
    if fold:
        options.update(cross_fit=True, targeting_scheme="fold")
    if bins:
        options["density_bins"] = bins
    data = frame(n, 3, strata, binary)
    estimator = TMLE(
        msm=MSM.linear(doses=(-1.0, 1.0), **declared),
        outcome_learner=LogisticRegression(max_iter=1000) if binary else LinearRegression(),
        treatment_learner=LogisticRegression(max_iter=1000),
        q_bounds=None if binary else (-30.0, 30.0),
        random_state=0,
        max_memory_bytes=HUGE,
        **options,
    )
    seen: dict[str, Any] = {}
    original = TMLE._point_memory_prediction

    def recording(self, *args, **kwargs):  # type: ignore[no-untyped-def]
        out = original(self, *args, **kwargs)
        if out is not None:
            seen["predicted"], seen["msm"] = int(out.predicted), float(out.msm)
        return out

    covariates = ["W0", "W1", "W2", *(["V"] if strata > 1 else [])]
    TMLE._point_memory_prediction = recording  # type: ignore[method-assign]
    try:
        traced, wall = _traced(lambda: estimator.fit(
            data, outcome="Y", treatment="A", treatment_kind="continuous",
            covariates=covariates, **({"strata": ["V"]} if strata > 1 else {})))
    finally:
        TMLE._point_memory_prediction = original  # type: ignore[method-assign]
    return {"traced": traced, "wall": round(wall, 1), **seen,
            "ratio": round(traced / seen["predicted"], 3) if seen.get("predicted") else None}


def curve_cell(n: int, bins: int | None, cross_fit: bool, n_jobs: int, p: int = 10
               ) -> dict[str, Any]:
    from cleverly.dose_response import DoseResponse
    from cleverly.estimators import DoseResponseTMLE, dose_response

    data = frame(n, p, 1, True)
    a = data["A"].to_numpy()
    q = np.quantile(a, [0.01, 0.25, 0.5, 0.75, 0.99])
    sd = float(a.std())
    declaration = DoseResponse(doses=tuple(float(x) for x in q[1:4]),
                               bandwidths=(0.5 * sd, 1.0 * sd),
                               support=(float(q[0]), float(q[4])))
    kwargs: dict[str, Any] = {"outcome_learner": LogisticRegression(max_iter=1000),
                              "treatment_learner": LogisticRegression(max_iter=1000),
                              "random_state": 0, "n_jobs": n_jobs, "cross_fit": cross_fit,
                              "max_memory_bytes": HUGE}
    if bins:
        kwargs["density_bins"] = bins
    estimator = DoseResponseTMLE(declaration, **kwargs)
    seen: dict[str, Any] = {}
    names = ("node_memory", "density_fit_memory", "_concurrent_folds")
    originals = {name: getattr(dose_response, name) for name in names}

    def recorder(name: str):  # type: ignore[no-untyped-def]
        def run(*args, **kw):  # type: ignore[no-untyped-def]
            out = originals[name](*args, **kw)
            seen[name] = out
            return out
        return run

    for name in names:
        setattr(dose_response, name, recorder(name))
    try:
        traced, wall = _traced(lambda: estimator.fit(
            data, outcome="Y", treatment="A",
            covariates=[f"W{j}" for j in range(p)]))
    finally:
        for name in names:
            setattr(dose_response, name, originals[name])
    mechanism, reading, kept = seen["density_fit_memory"]
    density = max(seen["_concurrent_folds"] * mechanism, reading + 2 * kept)
    # Part D (D2) margins the density phase; a source that predates it has no MARGIN there.
    density = math.ceil(getattr(dose_response, "MARGIN", 1.0) * density)
    after = kept + seen["node_memory"]
    predicted = max(density, after)
    return {"traced": traced, "wall": round(wall, 1), "predicted": int(predicted),
            "density": int(density), "nodes": int(after),
            "ratio": round(traced / predicted, 3)}


def cells() -> dict[str, Any]:
    grid: dict[str, Any] = {}
    base = {"layout": "linear", "strata": 1, "fold": False, "link": "identity",
            "cross_fit": True}
    variants = {
        "base": {},
        "modifier": {"layout": "modifier"},
        "weight function": {"layout": "weight function"},
        "strata 3": {"strata": 3},
        "fold-wise": {"fold": True},
        "logit": {"link": "logit"},
        "in sample": {"cross_fit": False},
    }
    for n in (2_000, 20_000):
        for bins in (8, 17, None):
            for name, change in variants.items():
                key = f"msm/n{n}/bins{bins or 'default'}/{name}"
                grid[key] = ("msm", {"n": n, "bins": bins, **base, **change})
    for n in (5_000, 20_000):
        for bins in (17, None):
            for cross_fit in (True, False):
                for n_jobs in (1, 2):
                    key = (f"curve/n{n}/bins{bins or 'default'}/"
                           f"{'cross-fitted' if cross_fit else 'in sample'}/jobs{n_jobs}")
                    grid[key] = ("curve", {"n": n, "bins": bins, "cross_fit": cross_fit,
                                           "n_jobs": n_jobs})
    # One in-sample design above the 64 MiB chunk cap: 20,000 rows x 501 columns is 80 MB.
    grid["curve/n20000/bins17/in sample/jobs1/design above the cap"] = (
        "curve", {"n": 20_000, "bins": 17, "cross_fit": False, "n_jobs": 1, "p": 500})
    return grid


def main() -> None:
    out = Path(sys.argv[1])
    wanted = sys.argv[2:]
    done = json.loads(out.read_text()) if out.exists() else {}
    warnings.simplefilter("ignore")
    for key, (kind, spec) in cells().items():
        if key in done or (wanted and not any(w in key for w in wanted)):
            continue
        try:
            record = msm_cell(**spec) if kind == "msm" else curve_cell(**spec)
        except Exception as error:  # noqa: BLE001 - a cell that fails is recorded
            record = {"error": f"{type(error).__name__}: {error}"}
        done[key] = record
        print(key, record, flush=True)
        out.write_text(json.dumps(done, indent=1) + "\n")
    ratios = [r["ratio"] for r in done.values() if r.get("ratio") is not None]
    print(f"{len(done)} cells, largest ratio {max(ratios) if ratios else None}")


if __name__ == "__main__":
    main()
