"""X142 9z ladder: the X158 dose routes with plan-9z.md's phase reading of process RSS.

Named in a cell spec as ``"../../rows/X142/9z-measurements/phase_routes.py:msm"`` (or
``curve``, ``curve_direct``), with the same data and ``route_options`` as
``rows/X142/X158-scale/dose_routes.py``, whose workloads these wrap, plus ``chunk_bytes`` (the
stacked prediction chunk's cap, for the Z-chunk cells). Run at ``n_jobs=1`` and
``repeats: 0``: the reading is of the worker process alone.

Plan section 3, "How the peak is measured":

1. at the start of the fit: ``malloc_trim(0)``, write 5 to ``/proc/self/clear_refs``, check
   that ``VmHWM`` now equals ``VmRSS`` (abort the probe otherwise), and take ``VmRSS`` as the
   baseline;
2. when the density fit of every fold returns (``fit_conditional_density`` as
   ``cleverly.estimators._nuisance`` calls it, before the outcome stage): read ``VmHWM`` (the
   density phase's peak), then ``malloc_trim(0)``, reset and check the same way;
3. at the end: read ``VmHWM`` (the post-density peak).

The readings are returned by the workload's ``measure`` stage and land in the record's
``measured``: ``baseline``, ``density_peak`` and ``post_density_peak`` (bytes of RSS above
the baseline), ``whole_fit_peak`` (their maximum), the density fit's training-table record
count and width when the fit reports them, and ``n_nodes`` (``K``) read from the result.
"""

from __future__ import annotations

import ctypes
import re
from typing import Any

from harness.routes import Context, Workload

_FIELD = re.compile(r"^(VmHWM|VmRSS):\s+(\d+) kB", re.M)


def _status() -> dict[str, int]:
    with open("/proc/self/status") as handle:
        text = handle.read()
    return {name: int(kb) * 1024 for name, kb in _FIELD.findall(text)}


def _trim() -> None:
    ctypes.CDLL("libc.so.6").malloc_trim(0)


def _reset() -> int:
    """Trim the heap, reset the high-water mark and return the RSS it was reset to."""
    _trim()
    with open("/proc/self/clear_refs", "w") as handle:
        handle.write("5")
    now = _status()
    # The kernel resets VmHWM to the current RSS; RSS can move by a page or two between the
    # two reads, so allow 1 MiB.
    if abs(now["VmHWM"] - now["VmRSS"]) > 2**20:
        raise RuntimeError(f"VmHWM did not reset: {now}")
    return now["VmRSS"]


def _phased(inner: Workload, ctx: Context) -> Workload:
    from cleverly.estimators import _nuisance, dose_response

    # ``chunk_bytes`` (the Z-chunk cells): the stacked prediction chunk's cap, in place of
    # ``_STACKED_BYTES`` in the node pass and in the curve's own count of it.
    chunk = ctx.options.get("chunk_bytes")
    stacked = _nuisance._STACKED_BYTES

    readings: dict[str, Any] = {}
    original = _nuisance.fit_conditional_density

    def density(*args: Any, **kwargs: Any) -> Any:
        out = original(*args, **kwargs)
        hwm = _status()["VmHWM"]
        readings["density_peak"] = max(readings.get("density_peak", 0), hwm - readings["baseline"])
        readings["density_returns"] = readings.get("density_returns", 0) + 1
        readings["after_density"] = _reset() - readings["baseline"]
        return out

    def fit() -> Any:
        readings.clear()
        _nuisance.fit_conditional_density = density
        if chunk:
            _nuisance._STACKED_BYTES = dose_response._STACKED_BYTES = int(chunk)
        try:
            readings["baseline"] = _reset()
            result = inner.fit()
            end = _status()["VmHWM"] - readings["baseline"]
        finally:
            _nuisance.fit_conditional_density = original
            _nuisance._STACKED_BYTES = dose_response._STACKED_BYTES = stacked
        if "density_peak" in readings:
            readings["post_density_peak"] = end
        else:
            readings["post_density_peak"] = None
            readings["density_peak"] = end
        readings["whole_fit_peak"] = max(end, readings["density_peak"])
        return result

    def measure(result: Any) -> dict[str, Any]:
        out = dict(readings)
        out["n_nodes"] = _nodes(result)
        if inner.measure is not None:
            out["inner"] = inner.measure(result)
        return out

    return Workload(fit=fit, plan=inner.plan, report=inner.report, plot=inner.plot,
                    design_bytes=inner.design_bytes, measure=measure)


def _nodes(result: Any) -> int | None:
    """``K``: the MSM's quadrature arms, or the curve's coarse rule nodes (its fine rule adds
    half as many again), where the result exposes them."""
    for path in (("nuisance", "msm", "n_arms"), ("n_nodes",), ("result", "n_nodes")):
        value: Any = result
        try:
            for name in path:
                value = getattr(value, name)
        except AttributeError:
            try:
                first = next(iter(result.values()))
                value = first
                for name in path:
                    value = getattr(value, name)
            except Exception:  # noqa: BLE001 - a missing figure is recorded as None
                continue
        if isinstance(value, int):
            return value
    return None


def _route(name: str):  # type: ignore[no-untyped-def]
    import os

    from harness.routes import resolve

    here = os.path.dirname(os.path.abspath(__file__))
    return resolve(os.path.join(here, "..", "X158-scale", f"dose_routes.py:{name}"))


def curve(ctx: Context) -> Workload:
    return _phased(_route("curve")(ctx), ctx)


def msm(ctx: Context) -> Workload:
    return _phased(_route("msm")(ctx), ctx)


def curve_direct(ctx: Context) -> Workload:
    return _phased(_route("curve_direct")(ctx), ctx)
