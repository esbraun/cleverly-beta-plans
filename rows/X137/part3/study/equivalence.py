"""X137 part 3: base-vs-candidate replicate slices of the studies whose fits part 3 touches.

Blip projection (curve, censored, ``weights=``, in-sample and the ladder law ride in its primary
and property cells), SNMM (3-level nodes and Markov orders in its canonical cells), the learned
regimen at 2 and 3 nodes, separable effects, the longitudinal TMLE/MSM/SDR routes that read the
shared row sources (with categorical and stochastic categorical nodes, Markov order, a long
horizon and a survival outcome), and hazard slices (the merge with main touched the hazard designs' memory
order).  Run from a cleverly-tmle worktree (base: main at part 3's branch point; candidate: part 3
head) with every BLAS pool pinned to one thread:

    OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 \
    NUMEXPR_NUM_THREADS=1 python <plans>/rows/X137/part3/study/equivalence.py run \
        --out <dir>/<arm> --jobs 4 [--only module ...]

    python <plans>/rows/X137/part3/study/equivalence.py compare <dir>/base <dir>/cand

``run`` refuses to start unless the five thread variables and every threadpoolctl pool are 1,
and records them in ``threads.json``.  It writes one ``<module>.csv.gz`` per study (skipping
modules already written, so a restart resumes at module granularity: a module cut short reruns
whole) and ``<module>.failed.txt`` when a module raises.  ``compare`` reports, per
study, whether every float is bitwise equal (the claim: part 3 is bit-identical) and
lists the timing columns it skipped, and flags a study when a replicate shows a flip (a row on one side only, a changed non-float field
or count) or an estimate with ``|delta| > 1e-8 * max(|psi|, SE)``.
"""

from __future__ import annotations

import argparse
import importlib
import inspect
import json
import sys
import traceback
from pathlib import Path

import numpy as np
import pandas as pd

#: Replicates per cell for the primary studies, and the property budget per fit set.
SLICES = {
    "blip_projection": 10,
    "blip_projection_ladder": 10,
    "canonical_structural_nested_mean": 10,
    "learned_regimen_ltmle": 10,
    "learned_regimen_ltmle_three_node": 10,
    "separable_effects": 10,
    "canonical_ltmle": 10,
    "canonical_ltmle_crossfit": 10,
    "canonical_longitudinal_msm": 10,
    "canonical_longitudinal_sdr": 10,
    "canonical_hazard_multinode": 10,
    "canonical_hazard_time_varying": 10,
    "canonical_point_survival_curve": 10,
    "canonical_categorical_ltmle": 10,
    "canonical_stochastic_categorical_ltmle": 10,
    "canonical_option_markov_order": 10,
    "canonical_long_horizon_ltmle": 10,
    "canonical_ltmle_survival": 10,
    "blip_projection_properties": 3,
    "structural_nested_mean_properties": 3,
    "learned_regimen_ltmle_properties": 3,
    "separable_effects_properties": 3,
    "hazard_time_varying_multinode_properties": 3,
}
TIMING = ("seconds", "elapsed", "wall", "time_s", "runtime")
COUNTS = ("steps", "halvings", "converged", "replayed", "lost", "failed", "chosen", "refused")
ESTIMATE = ("psi", "estimate", "plugin")
SE = ("std_error", "se")
#: The thread pools a run must have; ``run`` records them and refuses a mismatch.
THREAD_VARS = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
               "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS")


def check_threads(out: Path) -> None:
    """Refuse to run unless every pool is pinned to one thread; record what ran in threads.json."""
    import os

    from threadpoolctl import threadpool_info

    env = {v: os.environ.get(v) for v in THREAD_VARS}
    pools = [{"api": i.get("internal_api"), "threads": i.get("num_threads")} for i in threadpool_info()]
    if any(x != "1" for x in env.values()) or any(p_["threads"] != 1 for p_ in pools):
        sys.exit(f"every thread pool must be pinned to 1: env {env}, pools {pools}")
    seen = out / "threads.json"
    if seen.exists() and json.loads(seen.read_text())["env"] != env:
        sys.exit(f"{seen} records other thread pins")
    seen.write_text(json.dumps({"env": env, "pools": pools}, indent=1))


def run_module(name: str, replicates: int, jobs: int) -> pd.DataFrame:
    module = importlib.import_module(f"tests.studies.{name}")
    if hasattr(module, "draw_and_fit"):
        phase = module.draw_and_fit(replicates=replicates, n=module.STUDY.n, n_jobs=jobs)
        frame = phase.rows.copy()
        if phase.failures is not None and len(phase.failures):
            failures = phase.failures.copy()
            failures["failure_record"] = 1
            frame = pd.concat([frame, failures], ignore_index=True)
        return frame
    params = inspect.signature(module.generate_property_rows).parameters
    cap = "budget" if "budget" in params else "cap"
    return module.generate_property_rows(n_jobs=jobs, **{cap: replicates})


def run(out: Path, jobs: int, only: list[str] | None, cap: int | None = None) -> None:
    out.mkdir(parents=True, exist_ok=True)
    check_threads(out)
    for name, replicates in SLICES.items():
        if only and name not in only:
            continue
        replicates = min(replicates, cap) if cap else replicates
        target = out / f"{name}.csv.gz"
        if target.exists():
            print(f"skip {name} (written)", flush=True)
            continue
        print(f"start {name} R={replicates}", flush=True)
        try:
            frame = run_module(name, replicates, jobs)
        except Exception:
            (out / f"{name}.failed.txt").write_text(traceback.format_exc())
            print(f"FAILED {name}", flush=True)
            continue
        frame.to_csv(target, index=False, float_format="%.17g")
        print(f"done {name}: {len(frame)} rows", flush=True)


def _kind(column: str) -> str:
    low = column.lower()
    if any(word in low for word in TIMING):
        return "timing"
    if any(word in low for word in COUNTS):
        return "count"
    return "value"


def compare_frames(name: str, base: pd.DataFrame, cand: pd.DataFrame) -> dict[str, object]:
    report: dict[str, object] = {"study": name, "rows": [len(base), len(cand)]}
    flips: list[str] = []
    floats = [c for c in base.columns if pd.api.types.is_float_dtype(base[c])]
    keys = [c for c in base.columns if c not in floats and _kind(c) == "value"]
    if list(base.columns) != list(cand.columns):
        flips.append(f"columns differ: {sorted(set(base.columns) ^ set(cand.columns))}")
        return {**report, "flips": flips, "regenerate": True}
    base = base.sort_values(keys).reset_index(drop=True) if keys else base
    cand = cand.sort_values(keys).reset_index(drop=True) if keys else cand
    if len(base) != len(cand) or (keys and not base[keys].equals(cand[keys])):
        flips.append("row keys differ (a lost or added replicate, or a changed label)")
        return {**report, "flips": flips, "regenerate": True}
    worst: dict[str, float] = {}
    report["skipped_timing_columns"] = [c for c in base.columns if _kind(c) == "timing"]
    bitwise = True
    scale = None
    psi_cols = [c for c in floats if any(w == c.lower() or c.lower().endswith("_" + w) for w in ESTIMATE)]
    se_cols = [c for c in floats if any(w == c.lower() or c.lower().endswith("_" + w) for w in SE)]
    if psi_cols:
        scale = np.abs(base[psi_cols[0]].to_numpy(float))
        if se_cols:
            scale = np.maximum(scale, np.abs(base[se_cols[0]].to_numpy(float)))
    for c in floats:
        kind = _kind(c)
        if kind == "timing":
            continue
        a, b = base[c].to_numpy(float), cand[c].to_numpy(float)
        if not np.array_equal(np.isnan(a), np.isnan(b)):
            flips.append(f"{c}: NaN pattern differs")
            continue
        ok = ~np.isnan(a)
        delta = np.abs(a[ok] - b[ok])
        if np.any(delta > 0):
            bitwise = False
        if kind == "count":
            if np.any(delta > 0):
                flips.append(f"{c}: {int(np.sum(delta > 0))} rows differ")
            continue
        ref = scale[ok] if scale is not None else np.maximum(np.abs(a[ok]), 1.0)
        rel = delta / np.maximum(ref, 1e-300)
        worst[c] = float(np.max(rel, initial=0.0))
    # Non-float count columns (steps, converged, ... as integers or booleans) must match
    # exactly; they are neither keys nor floats, so the loops above skip them.
    for c in base.columns:
        if c in floats or c in keys or _kind(c) != "count":
            continue
        differ = base[c].astype(str).to_numpy() != cand[c].astype(str).to_numpy()
        if differ.any():
            flips.append(f"{c}: {int(differ.sum())} rows differ")
    exceed = {c: v for c, v in worst.items() if v > 1e-8}
    return {
        **report,
        "worst_scaled_difference": worst,
        "exceeding_1e-8": exceed,
        "flips": flips,
        "bitwise": bool(bitwise and not flips),
        "regenerate": bool(flips or exceed),
    }


def compare(base_dir: Path, cand_dir: Path) -> None:
    reports = []
    for side in (base_dir, cand_dir):
        t = side / "threads.json"
        reports.append({"threads": str(side), "record": json.loads(t.read_text()) if t.exists() else None})
    for name in SLICES:
        a, b = base_dir / f"{name}.csv.gz", cand_dir / f"{name}.csv.gz"
        if not (a.exists() and b.exists()):
            reports.append({"study": name, "missing": [str(p) for p in (a, b) if not p.exists()]})
            continue
        reports.append(compare_frames(name, pd.read_csv(a), pd.read_csv(b)))
    print(json.dumps(reports, indent=1, default=str))


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    r = sub.add_parser("run")
    r.add_argument("--out", type=Path, required=True)
    r.add_argument("--jobs", type=int, default=1)
    r.add_argument("--only", nargs="*")
    r.add_argument("--cap", type=int, help="smoke only: cap every slice")
    c = sub.add_parser("compare")
    c.add_argument("base", type=Path)
    c.add_argument("candidate", type=Path)
    args = parser.parse_args(argv)
    if args.command == "run":
        sys.path.insert(0, ".")
        run(args.out, args.jobs, args.only, args.cap)
    else:
        compare(args.base, args.candidate)


if __name__ == "__main__":
    main()
