"""Small checks of known draw adapters, gates and the frozen environment."""

import replay

print(replay.stamp()["versions"])
import masks
import numpy as np
import pandas as pd
import streams
from reduce_gates import binary, upper
from sampled import binary_sets

assert 0.0114 < upper(0, 400) < 0.0115
hits, misses = binary_sets(np.array([0, 1]), 1)
assert hits.tolist() == [1] and misses.tolist() == [0]
from tests.studies import default_band_properties as p

summary = pd.read_csv(p.STUDY.artifacts / "properties.csv")
for _, row in summary.iterrows():
    if row.role == "positive":
        result = binary(p.STUDY, p, summary, row, 2)
        assert result is not None
        print(row.cell, result)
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
