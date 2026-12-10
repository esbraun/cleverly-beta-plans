"""X167 scale route: Deep LTMLE (LTMLE with joint_learner=TDTransformer) at the end of study.

The joint learner is reachable only through the estimator object (the study API refuses
``joint_learner=``), so the route fits ``LTMLE(regimens, joint_learner=TDTransformer(...))``
on the harness longitudinal law.  Every setting not named below is at its default.

``route_options``:
- ``network``: "tiny" (d_model 8, one layer, one epoch: isolates token and copy memory and the
  library's own overhead), "default" (``TDTransformer()`` as shipped: the wall-time class) or
  "ensemble" (``TDTransformer.full_path_ensemble()``, the opt-in five-network fit).
- ``max_epochs``: override the epoch count of either network.
- ``n_networks``: override the member count (X167-F1 calibration grid).
- ``n_folds``: passed through when given.
- ``batch_size``: the network's training mini-batch, passed through when given.
- ``regimens``: the number of regimens R (default 2): 1 is ``always``; 2 adds ``never``; each
  further one starts treatment one node later (``from_1``, ``from_2``, ...), as the X163 LTMLE
  route builds them.
- ``joint_initial``: "network" (the estimator's default) or "stack".  Under "stack" the cell's
  learners (the spec's ``learner``) are passed as the recursion's outcome, pseudo-outcome,
  treatment and censoring learners; under "network" no learner is passed, as before.
- ``sidecar``: a path.  When given, every fit appends one JSON line there with the X167-F1 phase
  readings (below).  The route then imports torch inside ``fit`` (after a baseline reading), so
  the cold fit's rise includes torch and the network, as the guard's ``TORCH_BYTES`` counts it.
- ``traced``: with ``sidecar``, run ``tracemalloc`` from just before ``LTMLE.fit`` (torch already
  imported) and record the traced peak of each phase.  A traced fit is a separate cell from its
  resident-memory twin; never read timing or resident memory from a traced cell.

Phase readings (``sidecar``).  ``fit_networks`` (``cleverly.longitudinal.joint``) is wrapped
in this process: it runs in the parent at every ``n_jobs`` and the joint phase ends when it
returns (``joint_fold_fits`` frees the networks before the recursion or targeting).  Recorded:
``rss_baseline`` (before importing torch), ``rss_fit_start`` (just before
``LTMLE.fit``; torch is imported inside the fit, when the network is built, except in a traced
cell), ``hwm_joint`` (this process's ``VmHWM`` at the joint phase's end, after resetting it at
the fit's start, so the data generation's own high-water does not mask it: exact for this
process, since the joint phase is the fit's first large phase), ``hwm_end``; for
``n_jobs != 1`` a 0.1 s sampler of the summed PSS of this process and its children
(``pss_joint_peak``, ``pss_after_peak``) and the ``/dev/shm`` growth peak in each phase;
``traced_joint_peak`` and ``traced_after_peak`` when traced; the timestamps; and the counts the
guard's joint term reads (panel shapes, folds, members, module size and chunk rows).

``design_bytes`` is the widest float64 history design, as in the X163 LTMLE route, so the
"designs" multiple compares like with like.
"""

from __future__ import annotations

import json
import os
import resource
import shutil
import threading
import time
from typing import Any

import pandas as pd

from harness.routes import Context, Workload


def _regimens(k: int, nodes: int) -> dict[str, Any]:
    plans: dict[str, Any] = {"always": 1}
    if k >= 2:
        plans["never"] = 0
    start = 1
    while len(plans) < k and start < nodes:
        plans[f"from_{start}"] = tuple([0] * start + [1] * (nodes - start))
        start += 1
    if len(plans) != k:
        raise ValueError(f"{k} regimens need more than {nodes} nodes")
    return plans


def _rss() -> int:
    with open("/proc/self/statm") as handle:
        return int(handle.read().split()[1]) * os.sysconf("SC_PAGE_SIZE")


def _hwm() -> int:
    """This process's resident high-water mark (``VmHWM``), since the last :func:`_reset_hwm`."""
    with open("/proc/self/status") as handle:
        for line in handle:
            if line.startswith("VmHWM:"):
                return int(line.split()[1]) * 1024
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024


def _reset_hwm() -> bool:
    """Reset ``VmHWM`` to the current RSS (Linux 4.0+: write 5 to ``clear_refs``)."""
    try:
        with open("/proc/self/clear_refs", "w") as handle:
            handle.write("5")
        return True
    except OSError:
        return False


def _shm() -> int:
    try:
        return shutil.disk_usage("/dev/shm").used
    except OSError:
        return 0


class _Sampler:
    """Summed PSS of this process and its children, and ``/dev/shm`` growth, every 0.1 s."""

    def __init__(self) -> None:
        import psutil

        self.proc = psutil.Process()
        self.shm0 = _shm()
        self.peaks = {"joint": [0, 0], "after": [0, 0]}
        self.phase = "joint"
        self.stop = threading.Event()
        self.thread = threading.Thread(target=self.run, daemon=True)
        self.thread.start()

    def run(self) -> None:
        while not self.stop.is_set():
            total = 0
            for p in [self.proc, *self.proc.children(recursive=True)]:
                try:
                    total += p.memory_full_info().pss
                except Exception:  # a worker that exits mid-read
                    pass
            peak = self.peaks[self.phase]
            peak[0] = max(peak[0], total)
            peak[1] = max(peak[1], max(0, _shm() - self.shm0))
            self.stop.wait(0.1)

    def close(self) -> None:
        self.stop.set()
        self.thread.join()


def _counts(learner: Any, fitted: list[Any], tokens: Any, plans: Any, n_jobs: int) -> dict[str, Any]:
    """The counts the guard's joint term reads, from the fit's own objects."""
    import numpy as np

    from cleverly.learners.torch import transformer as tm

    network = fitted[0][2]
    spec = network.spec_
    state = network.state_
    params = int(sum(np.asarray(v).size for v in state.values()))
    trains = [len(f[0]) for f in fitted]
    tests = [len(f[1]) for f in fitted]
    return {
        "n": int(tokens.n),
        "S": int(tokens.length),
        "W": int(tokens.token_width),
        "compact_width": int(tokens.compact_width),
        "w_baseline": int(tokens.baseline.shape[1]),
        "w_covariates": [int(c.shape[1]) for c in tokens.covariates],
        "T": int(tokens.n_nodes),
        "R": len(plans),
        "horizons": int(spec.n_horizons),
        "folds": len(fitted),
        "n_fit_max": max(trains),
        "n_test_max": max(tests),
        "n_networks": int(learner.n_networks),
        "params": params,
        "d_model": int(spec.d_model),
        "n_heads": int(spec.n_heads),
        "n_layers": int(spec.n_layers),
        "d_ff": int(spec.d_ff),
        "batch_size": int(learner.batch_size),
        "predict_batch_size": learner.predict_batch_size,
        "chunk_bytes": int(tm._chunk_bytes()),
        "build_rows": int(tm._build_rows(tokens)),
        "forward_rows": int(tm._forward_rows(spec)),
        "keep_optimizer_state": bool(learner.keep_optimizer_state),
        "n_jobs": int(n_jobs),
        "effective_jobs": min(int(n_jobs), len(fitted)) if n_jobs > 0 else len(fitted),
    }


def build(ctx: Context) -> Workload:
    opts = ctx.options
    design = dict(ctx.truth.design)
    frame = ctx.frame
    nodes = len(design["treatment"])
    network = opts.get("network", "tiny")
    if network == "tiny":
        net_kw: dict[str, Any] = {"d_model": 8, "n_heads": 2, "n_layers": 1, "d_ff": 16, "max_epochs": 1}
    else:
        net_kw = {}
    ensemble = network == "ensemble"
    if "max_epochs" in opts:
        net_kw["max_epochs"] = int(opts["max_epochs"])
    if "n_networks" in opts:
        net_kw["n_networks"] = int(opts["n_networks"])
    if "batch_size" in opts:
        net_kw["batch_size"] = int(opts["batch_size"])
    est_kw: dict[str, Any] = {"random_state": ctx.random_state, "n_jobs": ctx.n_jobs}
    if "n_folds" in opts:
        est_kw["n_folds"] = opts["n_folds"]
    initial = opts.get("joint_initial", "network")
    if initial != "network":
        est_kw["joint_initial"] = initial
        est_kw.update(
            outcome_learner=ctx.outcome_learner(binary=True),
            pseudo_learner=ctx.learner_for(False),
            treatment_learner=ctx.treatment_learner(),
            censoring_learner=ctx.learner_for(True),
        )
    regimens = _regimens(int(opts.get("regimens", 2)), nodes)
    sidecar = opts.get("sidecar")
    traced = bool(opts.get("traced")) and sidecar is not None

    def fit() -> Any:
        reading: dict[str, Any] = {"hwm_before_reset": _hwm()}
        reading["hwm_reset"] = _reset_hwm()
        reading.update(rss_baseline=_rss(), hwm_baseline=_hwm(), t_start=time.time())
        from cleverly.learners.torch import TDTransformer
        from cleverly.longitudinal import LTMLE
        from cleverly.longitudinal import joint as joint_module

        learner = (
            TDTransformer.full_path_ensemble(random_state=0, **net_kw)
            if ensemble
            else TDTransformer(random_state=0, **net_kw)
        )
        est = LTMLE(regimens, joint_learner=learner, **est_kw)
        if sidecar is None:
            return est.fit(frame, **design)

        import tracemalloc

        if traced:
            import torch  # noqa: F401  (outside the traced window: the traced peak is the fit's arrays)

        sampler = _Sampler() if ctx.n_jobs != 1 else None
        shm0 = _shm()
        original_fit, original_tokens = joint_module.fit_networks, joint_module.panel_tokens
        seen: dict[str, Any] = {}

        def tokens_probe(*args: Any, **kwargs: Any) -> Any:
            seen["tokens"] = original_tokens(*args, **kwargs)
            return seen["tokens"]

        def fit_probe(data: Any, plans: Any, *args: Any, **kwargs: Any) -> Any:
            out = original_fit(data, plans, *args, **kwargs)
            reading["t_joint_end"] = time.time()
            reading["hwm_joint"] = _hwm()
            reading["rss_joint_end"] = _rss()
            reading["shm_joint_end"] = max(0, _shm() - shm0)
            if traced:
                reading["traced_joint_peak"] = tracemalloc.get_traced_memory()[1]
                tracemalloc.reset_peak()
            if sampler is not None:
                sampler.phase = "after"
            seen["counts"] = _counts(kwargs["learner"], out, seen["tokens"], plans, kwargs.get("n_jobs", 1))
            import torch

            seen["counts"]["torch_threads"] = int(torch.get_num_threads())
            seen["counts"]["torch_version"] = torch.__version__
            return out

        joint_module.fit_networks, joint_module.panel_tokens = fit_probe, tokens_probe
        reading["rss_fit_start"] = _rss()
        reading["t_fit_start"] = time.time()
        if traced:
            tracemalloc.start()
        try:
            result = est.fit(frame, **design)
        finally:
            joint_module.fit_networks, joint_module.panel_tokens = original_fit, original_tokens
            if traced:
                reading["traced_after_peak"] = tracemalloc.get_traced_memory()[1]
                tracemalloc.stop()
            if sampler is not None:
                sampler.close()
                reading["pss_joint_peak"], reading["shm_joint_peak"] = sampler.peaks["joint"]
                reading["pss_after_peak"], reading["shm_after_peak"] = sampler.peaks["after"]
            reading["t_end"] = time.time()
            reading["hwm_end"] = _hwm()
            reading["traced"] = traced
            reading["counts"] = seen.get("counts")
            with open(sidecar, "a") as handle:
                handle.write(json.dumps(reading) + "\n")
        return result

    def report(result: Any) -> Any:
        str(result.summary())
        return result.to_frame()

    baseline = frame[list(design["baseline"])]
    width = pd.get_dummies(baseline, drop_first=True).shape[1]
    history = width + sum(len(block) for block in design.get("time_varying", ())) + nodes
    return Workload(
        plan=None,
        fit=fit,
        report=report,
        design_bytes=8 * len(frame) * (history + 1),
    )
