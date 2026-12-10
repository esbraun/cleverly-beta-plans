"""Run the cells under OUT_ROOT one at a time, each in a fresh harness worker; skip finished ones.

Usage: ``python run.py OUT_ROOT [CELL_ID ...]`` with the tree under test's venv active and
``PYTHONPATH`` set to that tree's ``src`` (the harness adds its own root).  A cell is finished
when its ``record.json`` exists with a terminal status and, for a memory cell, its sidecar has a
line.  A cell interrupted by a machine restart has no record (or a ``running`` worker file) and is
rerun from scratch: its stale sidecar is deleted first.  Prints one line per cell.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys

HARNESS = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "..",
                                        "external-review", "library-audit-2026-12-06"))


def finished(cell_dir: str, spec: dict) -> bool:
    record = os.path.join(cell_dir, "record.json")
    if not os.path.exists(record):
        return False
    try:
        status = json.load(open(record)).get("status")
    except (OSError, ValueError):  # a record cut off by a restart: rerun the cell
        return False
    if status is None or status == "running":
        return False
    side = spec["route_options"].get("sidecar")
    return side is None or status != "completed" or (os.path.exists(side) and os.path.getsize(side) > 0)


def main() -> None:
    root = os.path.abspath(sys.argv[1])
    wanted = sys.argv[2:] or sorted(d for d in os.listdir(root) if os.path.exists(os.path.join(root, d, "spec.json")))
    for cid in wanted:
        cell_dir = os.path.join(root, cid)
        spec = json.load(open(os.path.join(cell_dir, "spec.json")))
        if finished(cell_dir, spec):
            print(cid, "skip", flush=True)
            continue
        side = spec["route_options"].get("sidecar")
        if side and os.path.exists(side):
            os.remove(side)
        subprocess.run([sys.executable, "-m", "harness", "cell", os.path.join(cell_dir, "spec.json"), "--out", cell_dir],
                       cwd=HARNESS, check=False)
        try:
            rec = json.load(open(os.path.join(cell_dir, "record.json")))
        except (OSError, ValueError):
            rec = {}
        print(cid, rec.get("status"), rec.get("peak_rss"), [round(f["wall"]) for f in rec.get("fits", [])], flush=True)


if __name__ == "__main__":
    main()
