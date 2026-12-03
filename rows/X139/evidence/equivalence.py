"""X139 plan 5.1: base-vs-candidate replicate slices of every study that fits CoxHazard.

Run from a cleverly-tmle checkout (base 628f4134 or the X139 candidate) with every BLAS pool
pinned to one thread:

    OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 \
    NUMEXPR_NUM_THREADS=1 python <plans>/rows/X139/evidence/equivalence.py run \
        --out <dir>/<arm> --jobs 2 [--only module ...]

    python <plans>/rows/X139/evidence/equivalence.py compare <dir>/base <dir>/candidate

``run`` writes one ``<module>.csv.gz`` per study (skipping modules already written, so a
restart resumes) and ``<module>.failed.txt`` when a module raises. ``compare`` applies the plan's
binary rule: a study regenerates when a replicate shows a flip (a row present on one side only,
a changed non-float field, or a changed count field such as steps or halvings) or an estimate
with ``|delta| > 1e-8 * max(|psi|, SE)``.
"""

from __future__ import annotations

import argparse
import importlib
import json
import sys
import traceback
from pathlib import Path

import numpy as np
import pandas as pd

#: Replicates per cell: 20, and 5 for the bootstrap studies (each fit is B refits).
SLICES = {
    "continuous_survival": 20,
    "continuous_survival_causes": 20,
    "continuous_survival_variance": 20,
    "continuous_survival_functionals": 20,
    "continuous_survival_bootstrap": 5,
    "continuous_survival_bootstrap_cross_fitted": 5,
    "refuter_calibration_continuous_survival": 20,
    "continuous_time_longitudinal": 20,
    "continuous_survival_properties": 20,
    "continuous_survival_causes_properties": 20,
    "continuous_survival_functionals_properties": 20,
    "continuous_survival_concrete": 20,
    "continuous_survival_bootstrap_screen": 5,
}
TIMING = ("seconds", "elapsed", "wall", "time_s", "runtime")
COUNTS = ("steps", "halvings", "converged", "replayed", "lost", "failed", "chosen", "refused")
ESTIMATE = ("psi", "estimate", "plugin")
SE = ("std_error", "se")


def run_module(name: str, replicates: int, jobs: int) -> pd.DataFrame:
    module = importlib.import_module(f"tests.studies.{name}")
    if name == "continuous_survival_concrete":
        rows = [
            row
            for cell in module.CELLS
            for r in range(replicates)
            for row in module.fit_replicate(cell, r)
        ]
        return pd.DataFrame(rows)
    if name == "continuous_survival_bootstrap_screen":
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            found = module.run(Path(tmp), module.all_fits()[:replicates], jobs)
        return pd.DataFrame(found)
    if hasattr(module, "draw_and_fit"):
        phase = module.draw_and_fit(replicates=replicates, n=module.STUDY.n, n_jobs=jobs)
        frame = phase.rows.copy()
        if phase.failures is not None and len(phase.failures):
            failures = phase.failures.copy()
            failures["failure_record"] = 1
            frame = pd.concat([frame, failures], ignore_index=True)
        return frame
    return module.generate_property_rows(n_jobs=jobs, budget=replicates)


def run(out: Path, jobs: int, only: list[str] | None) -> None:
    out.mkdir(parents=True, exist_ok=True)
    for name, replicates in SLICES.items():
        if only and name not in only:
            continue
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
        "regenerate": bool(flips or exceed),
    }


def compare(base_dir: Path, cand_dir: Path) -> None:
    reports = []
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
    c = sub.add_parser("compare")
    c.add_argument("base", type=Path)
    c.add_argument("candidate", type=Path)
    args = parser.parse_args(argv)
    if args.command == "run":
        sys.path.insert(0, ".")
        run(args.out, args.jobs, args.only)
    else:
        compare(args.base, args.candidate)


if __name__ == "__main__":
    main()
