"""Compare the X46 rerun's primary outputs with the baseline at a last-bit tolerance.

The rerun at 38ad7d05 refits the primary phase.  Main merges between e1b27e0f and 38ad7d05
changed src floating-point operation order, so the primary rows differ in the last bits.
This script passes when every key and discrete column is identical, every float agrees to
rtol 1e-12 / atol 1e-14, and every verdict and pass flag of the unchanged cells is identical.

    uv run python -I compare_primary.py C:\\x46\\repo2 07092dd43980ea626c7fc435bd71e1ff9e8dcbfe
"""

from __future__ import annotations

import io
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

STUDY = "tests/canonical/longitudinal_repeated_crossfit"
REDRAWN = ("simultaneous_coverage", "repeat_increment")
RTOL, ATOL = 1e-12, 1e-14


def old(repo: Path, commit: str, name: str) -> pd.DataFrame:
    data = subprocess.run(
        ["git", "show", f"{commit}:{STUDY}/{name}"], cwd=repo, capture_output=True, check=True
    ).stdout
    compression = "gzip" if name.endswith(".gz") else None
    return pd.read_csv(io.BytesIO(data), compression=compression, float_precision="round_trip")


def new(repo: Path, name: str) -> pd.DataFrame:
    return pd.read_csv(repo / STUDY / name, float_precision="round_trip")


def compare(label: str, a: pd.DataFrame, b: pd.DataFrame, keys: list[str]) -> list[str]:
    problems: list[str] = []
    if list(a.columns) != list(b.columns):
        return [f"{label}: columns differ {list(a.columns)} vs {list(b.columns)}"]
    if a.shape != b.shape:
        return [f"{label}: shape {a.shape} vs {b.shape}"]
    a = a.sort_values(keys, ignore_index=True)
    b = b.sort_values(keys, ignore_index=True)
    worst = 0.0
    for column in a.columns:
        x, y = a[column], b[column]
        if pd.api.types.is_float_dtype(x) and pd.api.types.is_float_dtype(y):
            xv, yv = x.to_numpy(), y.to_numpy()
            if not np.array_equal(np.isnan(xv), np.isnan(yv)):
                problems.append(f"{label}.{column}: NaN pattern differs")
                continue
            mask = ~np.isnan(xv)
            if not np.allclose(xv[mask], yv[mask], rtol=RTOL, atol=ATOL):
                delta = np.max(np.abs(xv[mask] - yv[mask]))
                problems.append(f"{label}.{column}: max |delta| {delta:.3g} beyond tolerance")
            elif mask.any():
                worst = max(worst, float(np.max(np.abs(xv[mask] - yv[mask]))))
        elif not x.equals(y):
            problems.append(f"{label}.{column}: discrete values differ")
    print(f"{label}: {a.shape}, max float |delta| {worst:.3g}, problems {len(problems)}")
    return problems


def main(repo: Path, commit: str) -> int:
    problems: list[str] = []
    problems += compare(
        "replicates",
        old(repo, commit, "replicates.csv.gz"),
        new(repo, "replicates.csv.gz"),
        ["implementation", "scenario", "replicate", "estimand"],
    )
    a, b = old(repo, commit, "property-replicates.csv.gz"), new(repo, "property-replicates.csv.gz")
    a = a.loc[~a["property"].isin(REDRAWN)].sort_values(["property", "cell", "replicate"], ignore_index=True)
    b = b.loc[~b["property"].isin(REDRAWN)].sort_values(["property", "cell", "replicate"], ignore_index=True)
    try:
        pd.testing.assert_frame_equal(a, b, check_exact=True)
        print(f"property-replicates outside {REDRAWN}: identical, {a.shape}")
    except AssertionError as error:
        problems.append(f"property-replicates outside {REDRAWN}: {error}")
    for name in ("summary.csv", "performance-tests.csv", "equivalence.csv"):
        a, b = old(repo, commit, name), new(repo, name)
        keys = [c for c in a.columns if a[c].dtype == object][:4] or list(a.columns[:1])
        problems += compare(name, a, b, keys)
    a, b = old(repo, commit, "properties.csv"), new(repo, "properties.csv")
    a = a.loc[~a["property"].isin(REDRAWN + ("repeat_stability",))]
    b = b.loc[~b["property"].isin(REDRAWN + ("repeat_stability",))]
    problems += compare("properties (unchanged families)", a, b, ["property", "cell"])
    for line in problems:
        print("PROBLEM", line)
    print("PASS" if not problems else "FAIL")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1]), sys.argv[2]))
