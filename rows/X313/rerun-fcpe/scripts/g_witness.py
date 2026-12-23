"""Prove that a resume reused its restored blocks.

``mark SCRATCH`` (after a restore, before the resume) needs a key with at least two blocks and adds
1e6 to the ``cpu_seconds`` of its first block. That column reaches only ``key.csv``. ``check OUT``
(after the resume) needs that key's ``cpu_seconds`` above 1e6: a refit would not carry the mark.
"""

import sys
from pathlib import Path

import pandas as pd

STAMP = Path.home() / "witness-key"

if sys.argv[1] == "mark":
    keys = [
        d
        for d in sorted(Path(sys.argv[2]).glob("*.chunks"))
        if len(list(d.glob("chunk-*.parquet"))) >= 2
    ]
    if not keys:
        sys.exit("no restored key has two blocks: the smoke tests nothing")
    block = keys[0] / "chunk-000000.parquet"
    rows = pd.read_parquet(block)
    rows["cpu_seconds"] += 1e6
    rows.to_parquet(block, index=False)
    STAMP.write_text(keys[0].name.removesuffix(".chunks"))
    print("marked", STAMP.read_text())
else:
    spent = float(pd.read_csv(Path(sys.argv[2]) / STAMP.read_text() / "key.csv")["cpu_seconds"].iloc[0])
    print("reused" if spent > 1e6 else "REFITTED", STAMP.read_text())
    sys.exit(spent <= 1e6)
