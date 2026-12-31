"""Small checks of known draw adapters, gates and the frozen environment."""

from pathlib import Path
import json, sqlite3, sys
import replay

print(replay.stamp()["versions"])
import streams, masks, bands
from reduce_gates import upper, extremes, binary
import pandas as pd

assert 0.0114 < upper(0, 400) < 0.0115
assert extremes(90, 100, 5) == ([(85, 100), (90, 100)], [(85, 95), (90, 95)])
from tests.studies import default_band_properties as p

summary = pd.read_csv(p.STUDY.artifacts / "properties.csv")
for _, row in summary.iterrows():
    if row.role == "positive":
        print(row.cell, binary(p.STUDY, p, summary, row, 2))
for slug in streams.modules:
    if not any(
        r["study"] == slug
        and (r["state"] == "closed" or slug == "thin-node-supplement")
        for r in streams.gates()
    ):
        continue
    for i, primary, key, seed, loop, rows in streams.binding(slug, 0, 2):
        if rows[0]["state"] == "closed" or slug == "thin-node-supplement":
            print(
                slug,
                i,
                rows[0]["stream"],
                masks.flag(slug, key, loop["draw"](key), rows),
            )
print("PASS")
