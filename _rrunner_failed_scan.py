"""Scan committed study artifacts for any failed or missing replicate (read only)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(sys.argv[1])
CANON = ROOT / "tests" / "canonical"

nonzero: list[str] = []
short: list[str] = []
checked_props = 0
checked_reps = 0
manifests = 0
manifest_failed: list[str] = []

for study in sorted(p for p in CANON.iterdir() if p.is_dir()):
    for name in ("properties.csv",):
        path = study / name
        if path.exists() and path.stat().st_size:
            frame = pd.read_csv(path)
            if "failed_replicates" in frame.columns:
                checked_props += 1
                bad = frame.loc[frame["failed_replicates"].fillna(0) != 0]
                if len(bad):
                    nonzero.append(f"{study.name}/{name}: {len(bad)} rows")
    for name in ("property-replicates.csv.gz",):
        path = study / name
        if path.exists():
            frame = pd.read_csv(path)
            if "failed_replicates" in frame.columns:
                checked_reps += 1
                bad = frame.loc[frame["failed_replicates"].fillna(0) != 0]
                if len(bad):
                    nonzero.append(f"{study.name}/{name}: {len(bad)} rows")
                for (prop, cell), group in frame.groupby(["property", "cell"]):
                    if len(group) != int(group["requested_replicates"].iloc[0]):
                        short.append(f"{study.name}/{prop}/{cell}")
    path = study / "manifest.json"
    if path.exists():
        manifests += 1
        text = path.read_text(encoding="utf-8")
        data = json.loads(text)

        def walk(node, trail=""):
            if isinstance(node, dict):
                for key, value in node.items():
                    lowered = key.lower()
                    if ("fail" in lowered or "error" in lowered) and isinstance(
                        value, (int, float)
                    ) and value:
                        manifest_failed.append(f"{study.name}: {trail}/{key}={value}")
                    walk(value, f"{trail}/{key}")
            elif isinstance(node, list):
                for index, value in enumerate(node):
                    walk(value, f"{trail}[{index}]")

        walk(data)

print(f"properties.csv with failed_replicates column: {checked_props}")
print(f"property-replicates.csv.gz with failed_replicates column: {checked_reps}")
print(f"manifests: {manifests}")
print("nonzero failed_replicates:", nonzero or "none")
print("short cells:", short or "none")
print("manifest nonzero fail/error counters:", manifest_failed or "none")
