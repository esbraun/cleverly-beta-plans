"""Compare the base and the head pickles that ``shift_probe.py`` wrote.

    python read_probe.py DIR [--all]

``DIR`` holds ``base/`` and ``head/`` with one pickle a study phase. One line a cell and estimate whose
rows differ: the pairs, the median and the largest relative move of the standard error, the coverage or
rejection count at each side with its discordant pairs, the smallest deciding df and the label.
"""

from __future__ import annotations

import argparse
import math
import pickle
from pathlib import Path

import numpy as np
import pandas as pd

parser = argparse.ArgumentParser()
parser.add_argument("folder", type=Path)
parser.add_argument("--all", action="store_true")
arguments = parser.parse_args()

table = []
for path in sorted((arguments.folder / "head").glob("*.pkl")):
    other = arguments.folder / "base" / path.name
    if not other.exists():
        continue
    head, base = (pickle.loads(p.read_bytes()) for p in (path, other))
    for part in (head["rows"], base["rows"], head["log"]):
        if "key" in part:  # a function's address in a key differs between two processes
            part["key"] = part["key"].str.replace(r" at 0x[0-9a-f]+", "", regex=True)
    a, b = head["rows"], base["rows"]
    if not len(a) or not len(b):
        print("no rows", path.stem)
        continue
    a, b = (f.assign(order=f.groupby("key").cumcount()) for f in (a, b))
    log = head["log"].set_index("key")
    pair = a.merge(b, on=["key", "order"], suffixes=("", "_base"))
    if "cell" in pair:
        names = ["property", "cell"]
    else:
        names = ["scenario", "estimand"]
    for name, group in pair.groupby(names, sort=False):
        moved = {}
        for column in ("estimate", "std_error"):
            x, y = (group[c].to_numpy(float) for c in (column, f"{column}_base"))
            with np.errstate(all="ignore"):
                r = np.abs(x - y) / (np.abs(y) if column == "std_error" else 1.0)
            r = np.where(np.isnan(x) & np.isnan(y), 0.0, r)
            moved[column] = r
        finite = np.isfinite(group["std_error"].to_numpy(float)) != np.isfinite(
            group["std_error_base"].to_numpy(float)
        )
        record = {
            "study": path.stem, "cell": "/".join(map(str, name)), "pairs": len(group),
            "estimate": float(np.nanmax(moved["estimate"])),
            "se_median": float(np.nanmedian(moved["std_error"])),
            "se_max": float(np.nanmax(moved["std_error"])), "inference_moved": int(finite.sum()),
        }  # fmt: skip
        for column in ("covered", "rejected"):
            if column in group:
                x, y = group[column].to_numpy(float), group[f"{column}_base"].to_numpy(float)
                record[column] = f"{y.sum():.0f}>{x.sum():.0f}"
                record[f"{column}_flips"] = int((x != y).sum())
        own = log.loc[log.index.intersection(group["key"].unique())]
        record["df_min"] = float(own["df"].min()) if "df" in own else math.nan
        record["sparse"] = int(own["sparse"].sum()) if "sparse" in own else 0
        table.append(record)
frame = pd.DataFrame(table)
if not arguments.all:
    flips = [c for c in frame if c.endswith("_flips")]
    frame = frame[
        (frame["se_max"] > 1e-10) | (frame["estimate"] > 1e-10) | (frame["inference_moved"] > 0)
        | frame[flips].fillna(0).gt(0).any(axis=1)
    ]  # fmt: skip
pd.set_option("display.width", 260, "display.max_rows", 2000, "display.max_colwidth", 70)
print(frame.round(5).to_string(index=False))
frame.to_csv(arguments.folder / "reading.csv", index=False)
