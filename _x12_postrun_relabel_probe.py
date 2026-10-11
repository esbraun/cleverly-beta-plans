"""Post-run review probe: how large are the shift-policies relabel differences? Not committed."""

import io
import subprocess
import sys

import numpy as np
import pandas as pd

WT = "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x12"
sys.path[:0] = [WT]
from tests.canonical.replay_committed import POLICY_LABELS, RESAMPLED, relabel  # noqa: E402

files = [
    "equivalence.csv",
    "performance-tests.csv",
    "properties.csv",
    "summary.csv",
    "replicates.csv.gz",
    "property-replicates.csv.gz",
]
for name in files:
    rel = f"tests/canonical/lmtp_shift/{name}"
    blob = subprocess.run(
        ["git", "-C", WT, "show", f"origin/main:{rel}"], capture_output=True, check=True
    ).stdout
    comp = "gzip" if name.endswith(".gz") else None
    before = relabel(
        pd.read_csv(io.BytesIO(blob), compression=comp, float_precision="round_trip"),
        POLICY_LABELS,
    )
    after = pd.read_csv(f"{WT}/{rel}", float_precision="round_trip")
    worst_elem, worst_col, worst_name = 0.0, 0.0, ""
    for column in after.columns:
        a, b = before[column], after[column]
        if not (pd.api.types.is_numeric_dtype(a) and pd.api.types.is_numeric_dtype(b)):
            continue
        x, y = a.to_numpy(dtype=float), b.to_numpy(dtype=float)
        d = np.abs(x - y)
        d[np.isnan(x) & np.isnan(y)] = 0.0
        if column in RESAMPLED.get(name, ()):
            rel_d = d / np.maximum(np.abs(x), np.abs(y))
            print(f"  RESAMPLED {name}:{column} max rel diff {np.nanmax(rel_d):.3g}")
            continue
        elem = d / np.maximum(np.abs(x), np.abs(y))
        elem[d == 0] = 0.0
        scale = np.nanmax(np.concatenate([np.abs(x), np.abs(y)]))
        col = d / scale if scale else d
        if np.nanmax(elem) > worst_elem:
            worst_elem, worst_name = float(np.nanmax(elem)), column
        worst_col = max(worst_col, float(np.nanmax(col)))
    print(f"{name}: worst per-element rel {worst_elem:.3g} ({worst_name}); worst column-scaled {worst_col:.3g}")
