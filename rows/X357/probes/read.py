"""Read the batches without assuming independent horizons."""

import sys
from pathlib import Path
import pandas as pd
import numpy as np


def read(name):
    return pd.read_csv(Path(__file__).with_name(name + ".csv")).sort_values(
        ["seed", "t"]
    )


def interior(d):
    return d[(d.label == "supported") & (d.cells == 0) & d.lo.notna()]


def report(d):
    a = interior(d)
    print(
        "fits",
        d.seed.nunique(),
        "supplied",
        d.lo.count(),
        "supported supplied",
        ((d.label == "supported") & d.lo.notna()).sum(),
    )
    print("interior fits", a.seed.nunique(), "estimates", len(a), "zero", sum(a.m == 0))
    print(
        a.groupby("t").agg(
            {
                "hit": ["size", "sum", "mean"],
                "wald": "mean",
                "m": "median",
                "kish": "median",
            }
        )
    )
    for key in ["hit", "wald"]:
        scores = (a[key] - a[key].mean()).groupby(a.seed).sum()
        print(
            key,
            a[key].sum(),
            a[key].mean(),
            "fit MCSE",
            np.linalg.norm(scores) / len(a),
        )
    print(
        "median Kish",
        a.kish.median(),
        "miss example",
        a[a.hit == 0].head(1).to_string(index=False),
    )


if __name__ == "__main__":
    for name in sys.argv[1:]:
        print(name)
        report(read(name))
