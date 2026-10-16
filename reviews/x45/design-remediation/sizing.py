"""Summarize the X45 design pilot: one tuple per cell, the shape the design test pins.

For each ``property/cell`` the tuple is ``(replicates, mean SE over empirical SD, relative SD of
the SE, mean bias over empirical SD, sqrt(n) times the empirical SD)``.  Run from the cleverly
checkout with ``PYTHONPATH=.``.
"""
import glob
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

PILOT = Path(__file__).resolve().parent / "pilot"


def load(prefixes=None) -> pd.DataFrame:
    paths = sorted(glob.glob(str(PILOT / "*.csv")))
    if prefixes:
        paths = [p for p in paths if any(Path(p).name.startswith(x) for x in prefixes)]
    return pd.concat([pd.read_csv(p, float_precision="round_trip") for p in paths], ignore_index=True)


def summary(rows: pd.DataFrame) -> dict:
    out = {}
    for (family, cell), group in rows.groupby(["property", "cell"]):
        est = group["estimate"].to_numpy()
        se = group["std_error"].to_numpy()
        truth = float(group["truth"].iloc[0])
        sd = est.std(ddof=1)
        out[f"{family}/{cell}"] = dict(
            k=len(group),
            n=int(group["n"].iloc[0]),
            ratio=float(se.mean() / sd),
            noise=float(se.std(ddof=1) / se.mean()),
            bias_over_sd=float((est.mean() - truth) / sd),
            sqrt_n_sd=float(sd * np.sqrt(group["n"].iloc[0])),
            coverage=float(group["covered"].mean()),
            cpu=float(group["cpu_seconds"].mean()) if "cpu_seconds" in group else np.nan,
        )
    return out


if __name__ == "__main__":
    rows = load(sys.argv[1:] or None)
    s = summary(rows)
    json.dump(s, open(PILOT.parent / "pilot_summary.json", "w"), indent=1)
    for k, v in s.items():
        print(k, {a: round(b, 4) for a, b in v.items()})
