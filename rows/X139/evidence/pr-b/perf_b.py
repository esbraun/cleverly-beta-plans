"""X139 PR B performance acceptance (plan 11.6, cells L1-L5): one measured fit per subprocess.

    PYTHONPATH=<tree>/src:<tree> python perf_b.py one L1 --out <file.json> [--trace]
    python perf_b.py pair L1 --runs 3 --base <tree> --cand <tree> --dir <outdir>

``one`` draws law CT (``tests/unit/_continuous_longitudinal_support.simulate_ct``) from a fixed
seed, adds the cell's extra baseline columns, optionally rounds the times to a grid (L3, L5), fits
``ContinuousLongitudinalTMLE`` once with the cell's settings and writes the wall time, the RSS
high-water, the phase times, the walk counts (candidate tree only), the guard's prediction
(candidate tree only), with ``--trace`` the tracemalloc peak, and the result frame (``to_frame``,
17 significant digits) beside the JSON with its SHA-256. ``pair`` alternates base and candidate
subprocesses (base first on odd runs). Every BLAS pool is pinned to one thread.

Cells (plan 11.6):

    L1   n 2,000, p 20                         resident; paired wall time
    L2   n 4,000, p 50, budget 13 GiB          admitted and completes
    L2s  L2 with budget 0.25 GiB               streams; frame equal to L2's; peak <= prediction
    L3   n 20,000, p 50, times on a 0.1 grid   completes; walk seconds per walked cell
    L4   n 300 / 2,000, p 2 / 50, whole / streamed: guard vs traced peak
    L5   n 100,000, p 50, times on a 0.1 grid  completes; phase split
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import resource
import subprocess
import sys
import time
import warnings
from pathlib import Path

PIN = {k: "1" for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                        "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS")}
GIB = 1 << 30
SEED = 20261203
HORIZONS = (10.0, 20.0)
GRID = HORIZONS[-1] / 200  # L3, L5: times rounded up to 1/200 of the last horizon
CELLS = {
    "L1": {"n": 2000, "p": 20},
    "L2": {"n": 4000, "p": 50, "budget": 13 * GIB},
    "L2s": {"n": 4000, "p": 50, "budget": GIB // 4},
    "L3": {"n": 20000, "p": 50, "rounded": True},
    "L5": {"n": 100000, "p": 50, "rounded": True},
}


def round_times(frame, grid: float):
    """Times rounded up to ``grid``, as plan 11.6 L3 declares.

    Every stop is rounded up to the grid and every start becomes the previous row's rounded stop,
    so a unit's intervals stay contiguous. Ties across units are kept. When two visits of a unit
    round onto one grid point, the interval between them has length zero and is dropped: the
    later visit's covariates and treatment carry on from that point (the two visits merge into
    the later one). When the unit's last visit rounds onto its end (event or censoring) time, the
    visit stays a visit and the end moves one grid step later.
    """
    import numpy as np

    out = frame.sort_values(["id", "start"], kind="stable").copy()
    # Integer grid indices, so every time is an exact multiple of the grid and ties stay tied.
    index = np.ceil(out["stop"].to_numpy() / grid - 1e-9).astype(np.int64)
    keep = np.ones(len(out), dtype=bool)
    ids = out["id"].to_numpy()
    start_index = np.zeros(len(out), dtype=np.int64)
    first = np.r_[True, ids[1:] != ids[:-1]]
    last = np.r_[ids[1:] != ids[:-1], True]
    previous = 0
    for i in range(len(out)):
        if first[i]:
            previous = 0
        if last[i]:
            # The end row: a visit (its start) on the end's grid point stays a visit.
            if index[i] <= previous:
                index[i] = previous + 1
        elif index[i] <= previous:
            keep[i] = False  # zero-length interval between two visits on one grid point
            continue
        start_index[i] = previous
        previous = index[i]
    out["start"], out["stop"] = start_index * grid, index * grid
    out = out[keep].reset_index(drop=True)
    return out


def build_frame(n: int, p: int, rounded: bool):
    import numpy as np

    from tests.unit._continuous_longitudinal_support import simulate_ct

    frame = simulate_ct(n, SEED % 1000)
    rng = np.random.default_rng(SEED)
    extra = [f"V{k}" for k in range(p - 2)]
    ids = frame["id"].to_numpy()
    values = rng.normal(size=(ids.max() + 1, len(extra)))
    for k, name in enumerate(extra):
        frame[name] = values[ids, k]
    if rounded:
        frame = round_times(frame, GRID)
    return frame, ["W1", "W2", *extra]


def run_one(args) -> None:
    import numpy as np

    from cleverly.survival import ContinuousLongitudinalTMLE, CoxHazard
    from cleverly.survival import _longitudinal_targeting as TG
    from cleverly.survival import longitudinal as L

    cell = dict(CELLS.get(args.cell, {}))
    if args.n:
        cell["n"] = args.n
    if args.p:
        cell["p"] = args.p
    budget = args.budget if args.budget is not None else cell.get("budget")
    t0 = time.perf_counter()
    frame, baseline = build_frame(cell["n"], cell["p"], bool(cell.get("rounded")))
    build_s = time.perf_counter() - t0
    from tests.unit._continuous_longitudinal_support import CT_COLUMNS

    columns = {**CT_COLUMNS, "baseline": baseline}
    phases: dict[str, float] = {}
    walks: list[dict] = []
    seen: dict = {}

    def timed(owner, name):
        if not hasattr(owner, name):
            return
        f = getattr(owner, name)

        def g(*a, **k):
            s = time.perf_counter()
            try:
                return f(*a, **k)
            finally:
                phases[name] = phases.get(name, 0.0) + time.perf_counter() - s

        setattr(owner, name, g)

    for name in ("_fit_cap", "_prefix", "_node_base", "_fit_continuation", "_pass", "_past_cap"):
        timed(L._Fit, name)
    timed(TG, "walk_node")
    stream = getattr(L, "stream", None)
    if stream is not None:  # candidate tree: the walk's counts and cells
        walk_blocks = stream.walk_blocks

        def counted(blocks, **kw):
            s = time.perf_counter()
            out = walk_blocks(blocks, **kw)
            walks.append({"rows": int(blocks.size), "passes": int(out.passes),
                          "replayed": int(out.replayed), "seconds": time.perf_counter() - s,
                          "resident": kw.get("resident")})
            return out

        stream.walk_blocks = counted
    if hasattr(L, "longitudinal_memory"):
        shape = L.longitudinal_memory

        def recorded(**kw):
            seen["memory"] = shape(**kw)
            return seen["memory"]

        L.longitudinal_memory = recorded
    run = L._Fit.run

    def wrapped(self):
        if args.force_stream:
            self.forced = (0,)
        out = run(self)
        seen.update(M=int(self.grid.size), U=int(self.visit_grid.size),
                    resident=getattr(self, "resident", None), predicted=getattr(self, "predicted", None))
        return out

    L._Fit.run = wrapped
    settings = dict(regimes={"always": 1, "never": 0}, reference="never", cross_fit=args.cross_fit,
                    random_state=0, max_memory_bytes=budget, n_jobs=args.jobs,
                    hazard_library=[CoxHazard("main")], visit_library=[CoxHazard("main")],
                    censoring_library=[CoxHazard("main")])
    if args.trace:
        import tracemalloc

        tracemalloc.start()
    status, error = "ok", None
    t0 = time.perf_counter()
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            result = ContinuousLongitudinalTMLE(list(HORIZONS), **settings).fit(frame, **columns)
    except Exception as exc:  # a refusal is a result here (L2 base)
        refused = type(exc).__name__ == "ContinuousSurvivalMemoryError"
        status, error, result = "refused" if refused else "error", f"{type(exc).__name__}: {exc}", None
    wall = time.perf_counter() - t0
    peak = None
    if args.trace:
        import tracemalloc

        peak = tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()
    out = Path(args.out)
    record = {"cell": args.cell, **cell, "budget": budget, "jobs": args.jobs, "force_stream": args.force_stream,
              "status": status, "error": error, "wall_s": wall, "build_s": build_s,
              "rss_kb": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss, "traced_peak": peak,
              "phases": phases, "rows": int(len(frame)), "units": cell["n"],
              "M": seen.get("M"), "U": seen.get("U"), "resident": seen.get("resident"),
              "predicted": seen.get("predicted")}
    memory = seen.get("memory")
    if memory is not None:
        # The prediction for the walk that ran: the streamed peak when the run was forced to
        # stream, otherwise the guard's own choice.
        record["predicted_run"] = memory.streamed if args.force_stream else seen.get("predicted")
        record["memory"] = {"streamed": memory.streamed, "whole": memory.whole,
                            "kept_block": memory.kept_block, "blocks": memory.blocks}
    if walks:
        M = seen.get("M") or 0
        cells = sum(w["rows"] * M * w["passes"] for w in walks)
        record["walks"] = {"count": len(walks), "passes": sum(w["passes"] for w in walks),
                           "replayed": sum(w["replayed"] for w in walks),
                           "seconds": sum(w["seconds"] for w in walks), "walked_cells": cells,
                           "seconds_per_cell": sum(w["seconds"] for w in walks) / cells if cells else None,
                           # The walk alone (no block construction); meaningful when every node
                           # is walked whole (resident null), as L1 and L3 compare it.
                           "walk_node_seconds_per_cell": phases.get("walk_node", 0.0) / cells if cells else None}
    if result is not None:
        summary = {k: v for k, v in vars(result.record).items()
                   if isinstance(v, (int, float, bool, str)) and not k.startswith("_")}
        summary["walks"] = [(w["passes"]) for w in walks]
        record["record_summary"] = summary
        table = result.to_frame()
        csv = out.with_suffix(".frame.csv")
        table.to_csv(csv, index=False, float_format="%.17g")
        record["frame_sha256"] = hashlib.sha256(csv.read_bytes()).hexdigest()
    import platform

    import numpy

    record["environment"] = {"python": platform.python_version(), "numpy": numpy.__version__,
                             "machine": platform.machine(), "cpus": os.cpu_count()}
    out.write_text(json.dumps(record, indent=1, default=str))
    print(json.dumps({k: record[k] for k in ("cell", "status", "wall_s", "traced_peak", "predicted", "resident")}, default=str), flush=True)


def child(tree: Path, argv: list[str]) -> None:
    env = {**os.environ, **PIN, "PYTHONPATH": f"{tree}/src:{tree}"}
    subprocess.run([sys.executable, __file__, "one", *argv], check=True, env=env, cwd=tree)


def run_pair(args) -> None:
    out = Path(args.dir)
    out.mkdir(parents=True, exist_ok=True)
    extra = [args.cell] + (["--jobs", str(args.jobs)])
    for r in range(1, args.runs + 1):
        order = [("base", args.base), ("cand", args.cand)]
        if r % 2 == 0:
            order.reverse()
        for arm, tree in order:
            target = out / f"{args.cell}-{arm}-{r}.json"
            if target.exists():
                continue
            child(Path(tree), [*extra, "--out", str(target)])


def main() -> None:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="mode", required=True)
    one = sub.add_parser("one")
    one.add_argument("cell")
    one.add_argument("--out", required=True)
    one.add_argument("--trace", action="store_true")
    one.add_argument("--budget", type=int)
    one.add_argument("--force-stream", action="store_true")
    one.add_argument("--cross-fit", action="store_true")
    one.add_argument("--jobs", type=int, default=1)
    one.add_argument("--n", type=int)
    one.add_argument("--p", type=int)
    pair = sub.add_parser("pair")
    pair.add_argument("cell")
    pair.add_argument("--runs", type=int, default=3)
    pair.add_argument("--base", required=True)
    pair.add_argument("--cand", required=True)
    pair.add_argument("--dir", required=True)
    pair.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args()
    if args.mode == "one":
        os.environ.update(PIN)
        run_one(args)
    else:
        run_pair(args)


if __name__ == "__main__":
    main()
