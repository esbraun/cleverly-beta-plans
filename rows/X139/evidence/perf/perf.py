"""X139 plan 5.2 performance acceptance: one measured run per subprocess.

    PYTHONPATH=<tree>/src python perf.py one K1 --n 20000 --q 101 --out <file.json> [--trace]
    python perf.py pair K1 --n 20000 --q 101 --runs 5 --base <tree> --cand <tree> --dir <outdir>

``one`` builds the cell's data from a fixed seed, runs the cell's public call once and writes the
wall time, the RSS high-water and (with --trace) the tracemalloc peak, plus a hazards checksum
file beside the JSON. ``pair`` alternates base and candidate subprocesses (base first on odd runs,
candidate first on even ones) and then one traced run per arm; every BLAS pool is pinned to one
thread unless the cell says otherwise.
"""

from __future__ import annotations

import argparse
import json
import os
import resource
import subprocess
import sys
import time
from pathlib import Path

PIN = {k: "1" for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                        "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS")}


def _cox_data(n: int, q: int, seed: int = 20261203):
    import numpy as np

    rng = np.random.default_rng(seed)
    X = np.column_stack([rng.binomial(1, 0.5, n), rng.normal(size=(n, q - 1))])
    beta = np.zeros(q)
    beta[: min(q, 6)] = [-0.4, 0.3, -0.2, 0.2, 0.1, -0.1][: min(q, 6)]
    T = rng.exponential(1.0 / (0.1 * np.exp(X @ beta)))
    C = rng.exponential(1.0 / 0.05, n)
    return X, np.minimum(T, C), (T <= C).astype(float)


def _survival_data(n: int, p: int, seed: int = 20261203):
    import numpy as np
    import pandas as pd

    rng = np.random.default_rng(seed)
    W = rng.normal(size=(n, p))
    a = rng.binomial(1, 1.0 / (1.0 + np.exp(-0.3 * W[:, 0])))
    T = rng.exponential(1.0 / np.exp(-1.0 + 0.3 * W[:, 0] - 0.4 * a + 0.2 * W[:, 1]))
    C = rng.exponential(1.0 / 0.15, n)
    t = np.minimum(T, C)
    frame = pd.DataFrame(W, columns=[f"w{k}" for k in range(p)])
    frame["a"], frame["t"], frame["d"] = a, t, (T <= C).astype(int)
    return frame


def run_one(cell: str, n: int, q: int, trace: bool, out: Path, jobs: int) -> None:
    import numpy as np

    if trace:
        import tracemalloc

        tracemalloc.start()
    stages: dict[str, float] = {}
    held = [0]

    def mark() -> None:
        # The fit's own peak: traced memory above what is held when it starts (the imports
        # and the data are not the fit's).
        if trace:
            held[0] = tracemalloc.get_traced_memory()[0]
            tracemalloc.reset_peak()

    t0 = time.perf_counter()
    if cell in ("K1", "K1b", "K2"):
        from cleverly.survival import CoxHazard

        X, tt, d = _cox_data(n, q)
        stages["data"] = time.perf_counter() - t0
        terms = "treatment" if cell == "K2" else "main"
        mark()
        start = time.perf_counter()
        model = CoxHazard(terms).fit(X, tt, d)
        stages["fit"] = time.perf_counter() - start
        fit_peak = tracemalloc.get_traced_memory()[1] - held[0] if trace else None
        grid = np.linspace(0.0, float(np.nanmax(model.baseline_times_)), 9)
        check = np.asarray(model.cumulative_hazard(X[:50], grid))
        extra = {"converged": bool(model.converged_), "coef_head": model.coef_[:3].tolist()}
    elif cell in ("K3", "K5"):
        from cleverly.survival import ContinuousSurvivalTMLE, engine
        from cleverly.survival.data import ContinuousSurvivalData

        frame = _survival_data(n, q)
        p = q
        data = ContinuousSurvivalData(
            frame["t"].to_numpy(), frame["d"].to_numpy(), frame["a"].to_numpy(),
            frame[[f"w{k}" for k in range(p)]].to_numpy(),
            ("t", "d", "a", *[f"w{k}" for k in range(p)]), None, "pandas",
        )
        stages["data"] = time.perf_counter() - t0
        est = ContinuousSurvivalTMLE([1.0, 2.0], random_state=1, n_jobs=jobs)
        hazards = engine.InitialHazards
        marks: dict[str, float] = {}
        mark()
        start = time.perf_counter()

        def stop(*args, **kwargs):
            marks["nuisance"] = time.perf_counter() - start
            if trace:
                marks["peak"] = tracemalloc.get_traced_memory()[1] - held[0]
            raise _Stop()

        class _Stop(Exception):
            pass

        engine.InitialHazards = stop  # end of the nuisance phase
        try:
            est.fit_data(data)
        except _Stop:
            pass
        finally:
            engine.InitialHazards = hazards
        stages["nuisance"] = marks["nuisance"]
        fit_peak = marks.get("peak")
        check = np.zeros(1)
        extra = {}
    else:
        raise SystemExit(f"unknown cell {cell}")
    total = time.perf_counter() - t0
    record = {
        "cell": cell, "n": n, "q": q, "jobs": jobs, "seconds": total, "stages": stages,
        "maxrss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss, **extra,
    }
    if trace:
        record["traced_peak"] = tracemalloc.get_traced_memory()[1]
        record["fit_traced_peak"] = fit_peak
    import cleverly

    record["tree"] = str(Path(cleverly.__file__).parents[2])
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(record))
    np.save(out.with_suffix(".npy"), check)
    print(json.dumps(record), flush=True)


def pair(cell: str, n: int, q: int, runs: int, base: Path, cand: Path, outdir: Path,
         jobs: int, timeout: float) -> None:
    env0 = {**os.environ, **PIN}
    plan = []
    for r in range(runs):
        arms = [("base", base), ("cand", cand)]
        plan.extend(arms if r % 2 == 0 else arms[::-1])
    plan.extend([("base", base), ("cand", cand)])  # traced
    for i, (arm, tree) in enumerate(plan):
        traced = i >= 2 * runs
        name = f"{cell}_{n}_{q}_j{jobs}_{arm}_{'trace' if traced else i // 2}.json"
        target = outdir / name
        if target.exists():
            continue
        cmd = [sys.executable, __file__, "one", cell, "--n", str(n), "--q", str(q),
               "--out", str(target), "--jobs", str(jobs)] + (["--trace"] if traced else [])
        env = {**env0, "PYTHONPATH": str(tree / "src")}
        try:
            subprocess.run(cmd, env=env, cwd=tree, check=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            target.write_text(json.dumps({"cell": cell, "n": n, "q": q, "arm": arm,
                                          "censored_at_seconds": timeout}))
            print(f"censored {name} at {timeout}s", flush=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    o = sub.add_parser("one")
    o.add_argument("cell"); o.add_argument("--n", type=int); o.add_argument("--q", type=int)
    o.add_argument("--out", type=Path); o.add_argument("--trace", action="store_true")
    o.add_argument("--jobs", type=int, default=1)
    pr = sub.add_parser("pair")
    pr.add_argument("cell"); pr.add_argument("--n", type=int); pr.add_argument("--q", type=int)
    pr.add_argument("--runs", type=int, default=5); pr.add_argument("--base", type=Path)
    pr.add_argument("--cand", type=Path); pr.add_argument("--dir", type=Path)
    pr.add_argument("--jobs", type=int, default=1); pr.add_argument("--timeout", type=float, default=1800)
    a = ap.parse_args()
    if a.cmd == "one":
        run_one(a.cell, a.n, a.q, a.trace, a.out, a.jobs)
    else:
        pair(a.cell, a.n, a.q, a.runs, a.base, a.cand, a.dir, a.jobs, a.timeout)


if __name__ == "__main__":
    main()
