"""Run the X170 re-measure cells in order, resuming: ``python run.py OUT`` from the harness's
parent folder (``external-review/library-audit-2026-12-06``). A finished cell is skipped."""

from __future__ import annotations

import json
import os
import sys

ORDER = (
    "after-n10000",
    "all-n10000",
    "b1g-n10000",
    "model-n10000",
    "model-all-n10000",
    "long-n10000",
    "long-all-n10000",
    "after-n30000",
    "ret-n30000",
    "b1g-n30000",
    "after-R0",
)

if __name__ == "__main__":
    # Run from the audit folder: the harness package sits there, not beside this script.
    sys.path.insert(0, os.getcwd())
    from harness import ladders

    here = os.path.dirname(os.path.abspath(__file__))
    specs = []
    for name in ORDER:
        with open(os.path.join(here, "specs", f"{name}.json"), encoding="utf-8") as handle:
            specs.append(json.load(handle))
    ladders.run(specs, sys.argv[1])
