"""X142 9z Part E: base against head on the dose-response curve study's cells.

Part E's row-block layout predicts each node design from the same bytes in a chunk of other
neighbours, so a node prediction can move in its last bits (OpenBLAS rounds by address). This
replays the registered curve study (``tests/studies/dose_response_properties.py``): the band
fit (the 15-pair binary declaration, which also gives the calibration pair) and every
robustness configuration, on their declared draws, for the first ``--replicates`` replicates,
once with the base worktree and once with the head, each in its own process at one BLAS
thread. For every fit it records every numeric column of ``result.to_frame()`` and
``quadrature_shift``, and compares base and head at the tolerance plan-9z.md (rev 4.6, Part E)
declares before the run: relative 1e-10 with an absolute floor of 1e-12 times the column's
largest magnitude; ``quadrature_shift`` at an absolute 1e-8 (ruling 4.2).

    python rows/X142/9z-measurements/curve_identity.py \
        --base <base worktree> --head <head worktree> --out <json> [--replicates 3]
"""

from __future__ import annotations

import argparse
import json
import os
import pickle
import subprocess
import sys
import tempfile
from pathlib import Path

RTOL, FLOOR, SHIFT_ATOL = 1e-10, 1e-12, 1e-8


def _side(root: str, replicates: int, dump: str) -> None:
    import warnings

    import numpy as np

    sys.path.insert(0, root)
    from tests.studies import dose_response_properties as study

    warnings.simplefilter("ignore")
    fits: dict[str, dict[str, list[float]]] = {}
    for key in study._keys(replicates):
        family, label, replicate, _ = key
        frame = study._draw(key)
        if family == study.SIMULTANEOUS:
            result = study.band_fit(frame)
        else:
            result, plug_in = study.robustness_fit(frame, label)
        table = result.to_frame()
        record = {
            column: [float(v) for v in table[column].to_numpy()]
            for column in table.columns
            if table[column].dtype.kind == "f"
        }
        shift = getattr(result, "quadrature_shift", None)
        if shift is not None:
            record["quadrature_shift"] = [float(v) for v in np.ravel(shift)]
        if family != study.SIMULTANEOUS:
            record["plug_in"] = [float(plug_in)]
        fits[f"{family}/{label}/{replicate}"] = record
    with open(dump, "wb") as handle:
        pickle.dump(fits, handle)


def _run(root: str, replicates: int) -> dict[str, dict[str, list[float]]]:
    with tempfile.TemporaryDirectory() as scratch:
        dump = os.path.join(scratch, "fits.pkl")
        env = {**os.environ, "PYTHONPATH": os.path.join(root, "src"), "OMP_NUM_THREADS": "1",
               "OPENBLAS_NUM_THREADS": "1", "MKL_NUM_THREADS": "1"}
        subprocess.run([sys.executable, __file__, "--side", root, "--replicates",
                        str(replicates), "--dump", dump], check=True, env=env, cwd=root)
        with open(dump, "rb") as handle:
            return pickle.load(handle)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base")
    parser.add_argument("--head")
    parser.add_argument("--out")
    parser.add_argument("--replicates", type=int, default=3)
    parser.add_argument("--side")
    parser.add_argument("--dump")
    args = parser.parse_args()
    if args.side:
        _side(args.side, args.replicates, args.dump)
        return
    base = _run(args.base, args.replicates)
    head = _run(args.head, args.replicates)
    import numpy as np

    worst: dict[str, float] = {}
    failures: list[str] = []
    for fit, columns in base.items():
        for column, values in columns.items():
            a = np.asarray(values)
            b = np.asarray(head[fit][column])
            if column == "quadrature_shift":
                ok = np.allclose(b, a, rtol=0.0, atol=SHIFT_ATOL, equal_nan=True)
            else:
                scale = float(np.nanmax(np.abs(a))) if a.size and np.isfinite(a).any() else 0.0
                ok = np.allclose(b, a, rtol=RTOL, atol=FLOOR * scale, equal_nan=True)
            with np.errstate(invalid="ignore", divide="ignore"):
                rel = np.nanmax(np.abs(b - a) / np.maximum(np.abs(a), 1e-300)) if a.size else 0.0
            worst[column] = max(worst.get(column, 0.0), float(rel))
            if not ok:
                failures.append(f"{fit} {column}")
    out = {"fits": len(base), "worst_relative": worst, "failures": failures,
           "tolerance": {"rtol": RTOL, "floor": FLOOR, "quadrature_shift_atol": SHIFT_ATOL}}
    Path(args.out).write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))
    if failures:
        sys.exit(1)


if __name__ == "__main__":
    main()
