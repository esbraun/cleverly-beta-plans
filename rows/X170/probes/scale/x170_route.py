"""X170 harness route: continuous-time competing-risks TMLE (ContinuousSurvivalTMLE).

Data family ``point`` with ``categorical="codes"`` (the continuous container refuses string
columns: X163-F1 residual); its binary outcome is dropped. The route draws exact event times from
the X170 law (../law.py coefficients) on the first two continuous covariates and the family's
treatment, so every event time is distinct: the walk's grid has about one point per event
before the last target time.

``route_options``:
- ``horizons``: target times (default [0.5, 1, 2]);
- ``restricted``: restricted horizons (default []);
- ``causes``: 1 or 2 (default 2);
- ``cross_fit``: default True;
- ``treatment``: ``"default"`` (the engine's selection, the R0 cell) or ``"cell"`` (the cell's
  treatment learner through ctx, the R1 CatBoost cell);
- ``n_folds``: default 10 (the engine default);
- ``variance``: passed to the engine when given (default: the engine's ``"switched"``);
- ``hazard``: ``"default"`` (the engine's Cox library) or ``"subclass"`` (one
  ``CoxHazard("main")`` subclass for every cause and censoring: the same fit, but the walk calls
  the model to rebuild a block, the model-calling cell of plan-f3 section 5);
- ``tol``, ``max_iter``, ``step_size``: passed to the engine when given (the long-walk cell).

Every fit logs each walk pass and the walk plan (kept blocks, predicted peak) to stderr, which
the harness keeps in ``worker.log``, and ``measure`` returns them with the model calls.
"""

from __future__ import annotations

from typing import Any

import json
import logging
import sys
import time

import numpy as np

from harness.routes import Context, Workload

B = {1: (-1.5, (0.5, 0.3), -1.0), 2: (-2.0, (-0.5, 0.2), -0.5)}
K = (-1.9, (0.2, 0.0))


def _called(terms: str) -> Any:
    """``CoxHazard(terms)`` as a subclass: the same fit, but the walk's blocks call its model."""
    from cleverly.survival import CoxHazard

    global _CALLED
    if _CALLED is None:

        class Called(CoxHazard):
            """``CoxHazard`` itself under another class, so the walk rebuilds a block by calling
            the model (``_chunked`` kind ``"model"``) rather than from its factors.  Its
            ``cumulative_hazard`` calls, rows and seconds are counted, so the cap's cost can be
            priced for a learner whose predict costs more per row."""

            def cumulative_hazard(self, X: Any, times: Any) -> Any:
                started = time.perf_counter()
                out = super().cumulative_hazard(X, times)
                TRACE["predict_calls"] += 1
                TRACE["predict_rows"] += int(np.shape(X)[0])
                TRACE["predict_seconds"] += time.perf_counter() - started
                return out

        _CALLED = Called
    return _CALLED(terms)


_CALLED: Any = None

#: What one fit's walk did, reset at the start of each fit: the walk plan's kept blocks and
#: predicted peaks (from ``resident_blocks``), each pass's log line, and the model calls.
TRACE: dict[str, Any] = {}


def _reset() -> None:
    TRACE.clear()
    TRACE.update(predict_calls=0, predict_rows=0, predict_seconds=0.0, passes=[], plan=None)


def _peak_rss() -> int:
    import resource

    return int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss) * 1024


class _PassHandler(logging.Handler):
    def emit(self, record: logging.LogRecord) -> None:
        if record.getMessage().startswith("continuous-time walk pass"):
            passes, kind, step, seconds, replayed, kept, blocks = record.args  # type: ignore[misc]
            TRACE.setdefault("passes", []).append(
                {"pass": passes, "kind": kind, "step": step, "seconds": round(seconds, 3),
                 "replayed": replayed, "kept": kept, "blocks": blocks})
        print(time.strftime("%H:%M:%S"), record.getMessage(), file=sys.stderr, flush=True)


def _instrument() -> None:
    """Log every walk pass and record the walk plan, once per worker process."""
    from cleverly.survival import _memory, engine

    if getattr(engine.resident_blocks, "_x170", False):
        return
    log = logging.getLogger("cleverly.survival._chunked")
    log.setLevel(logging.INFO)
    log.addHandler(_PassHandler())
    original = engine.resident_blocks

    def resident_blocks(plan: Any, max_memory_bytes: Any) -> int:
        kept = original(plan, max_memory_bytes)
        try:
            _trace_plan(plan, kept)
        except Exception as error:  # the trace never changes or stops a fit
            TRACE["plan"] = {"kept_blocks": int(kept), "trace_error": repr(error)}
        return kept

    def _trace_plan(plan: Any, kept: int) -> None:
        peak = _memory.peak_bytes(**plan.shape)
        TRACE["plan"] = {
            "kept_blocks": int(kept), "blocks": len(plan.bounds),
            "block_units": int(plan.shape["block"]), "walk_grid": int(plan.shape["kept"]),
            "predicted_peak_bytes": int(peak.bytes), "predicted_phase": str(peak.phase),
            "peak_rss_before_walk": _peak_rss(),
        }
        print(time.strftime("%H:%M:%S"), "walk plan", json.dumps(TRACE["plan"]),
              file=sys.stderr, flush=True)

    resident_blocks._x170 = True  # type: ignore[attr-defined]
    engine.resident_blocks = resident_blocks


def frame_for(ctx: Context) -> tuple[Any, list[str]]:
    f = ctx.frame.copy()
    base = [c for c in f.columns if c not in ("Y", "A")]
    x1, x2 = f["x001"].to_numpy(float), f["x002"].to_numpy(float)
    a = f["A"].to_numpy(float)
    rng = np.random.default_rng(1700 + ctx.random_state)
    causes = int(ctx.options.get("causes", 2))
    lam = {j: np.exp(b0 + b[0] * x1 + b[1] * x2 + c * a) for j, (b0, b, c) in B.items()}
    if causes == 1:
        lam = {1: lam[1]}
    tot = sum(lam.values())
    t = rng.exponential(1 / tot)
    cause = np.where(rng.uniform(size=len(f)) < lam[1] / tot, 1, 2) if causes == 2 else 1
    c = rng.exponential(1 / np.exp(K[0] + K[1][0] * x1 + K[1][1] * x2))
    f["time"] = np.minimum(t, c)
    f["event"] = np.where(t <= c, cause, 0)
    return f.drop(columns=["Y"]), base


def build(ctx: Context) -> Workload:
    from cleverly.survival import ContinuousSurvivalTMLE

    opts = ctx.options
    f, base = frame_for(ctx)
    kw: dict[str, Any] = dict(
        restricted_horizons=tuple(opts.get("restricted", ())),
        cross_fit=bool(opts.get("cross_fit", True)),
        n_folds=int(opts.get("n_folds", 10)),
        random_state=ctx.random_state,
        n_jobs=ctx.n_jobs,
    )
    if opts.get("treatment", "default") == "cell":
        kw["treatment_learner"] = ctx.treatment_learner()
    if "variance" in opts:
        kw["variance"] = str(opts["variance"])
    if opts.get("hazard", "default") == "subclass":
        kw["hazard_library"] = (_called("main"),)
        kw["censoring_library"] = (_called("main"),)
    if "tol" in opts:
        kw["tol"] = float(opts["tol"])
    if "max_iter" in opts:
        kw["max_iter"] = int(opts["max_iter"])
    if "step_size" in opts:
        kw["step_size"] = float(opts["step_size"])
    _instrument()
    if ctx.max_memory_bytes is not None:
        kw["max_memory_bytes"] = ctx.max_memory_bytes
    horizons = tuple(opts.get("horizons", (0.5, 1.0, 2.0)))

    def fit() -> Any:
        _reset()
        return ContinuousSurvivalTMLE(horizons, **kw).fit(
            f, time="time", event="event", treatment="A", baseline=base
        )

    def plan() -> Any:
        return ContinuousSurvivalTMLE(horizons, **kw)._planned_fits(
            f, time="time", event="event", treatment="A", baseline=base
        )

    def report(result: Any) -> Any:
        str(result.summary())
        return result.to_frame()

    def measure(result: Any) -> dict[str, Any]:
        rec = result.record
        return {"grid_size": rec.grid_size, "steps": rec.steps, "converged": rec.converged,
                "labels": sorted({v.support.label for v in result.values()}),
                "events": int((f["event"] > 0).sum()), "halvings": rec.halvings,
                "walk": {k: v for k, v in TRACE.items()}}

    return Workload(fit=fit, plan=plan, report=report, measure=measure,
                    design_bytes=8 * len(f) * (len(base) + 3))
