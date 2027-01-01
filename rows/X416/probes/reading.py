from itertools import product

import numpy as np
import pandas as pd
from shards import census, need


def read(task, frame, missing, rule):
    need(
        rule
        in {
            "shown_only",
            "delivered_floor",
            "split",
            "shown_upper",
            "worst_upper",
            "worst_band",
            "report",
            "forbidden",
        },
        "Missing withheld rule",
    )
    need(
        pd.api.types.is_integer_dtype(frame.replicate)
        and not frame.replicate.isna().any(),
        "invalid replicate",
    )
    need(
        frame.columns.is_unique and frame.cell.map(lambda x: type(x) is str).all(),
        "invalid cell",
    )
    census(
        "Row",
        product(task.outputs, range(task.start, task.stop)),
        [*zip(frame.cell, frame.replicate), *missing],
    )
    for col in ("covered", "withheld"):
        need(col in frame, f"Invalid coverage: missing {col}")
        bad = ~frame[col].isin([0, 1])
        if bad.any():
            raise ValueError(f"Invalid coverage at {frame.index[bad].tolist()}: {col}")
    held = frame.withheld.eq(1)
    need(
        not frame.covered[held].any() and (rule != "forbidden" or not held.any()),
        "contradictory withheld",
    )
    if "truth" in frame:
        need(frame.truth.notna().all() and np.isfinite(frame.truth).all(), "truth")
    if "low" in frame or "high" in frame:
        need({"low", "high", "truth"} <= set(frame.columns), "interval")
        shown = frame[~held]
        need(
            frame.loc[held, ["low", "high"]].isna().all().all()
            and shown[["low", "high"]].notna().all().all()
            and np.isfinite(shown[["low", "high"]]).all().all()
            and (shown.low <= shown.high).all()
            and shown.truth.between(shown.low, shown.high).eq(shown.covered).all(),
            "interval",
        )
    return len(frame), int(held.sum()), int(frame.covered.sum())


def legs(n, w, h, rule):
    need(0 <= h <= n - w <= n and n > w, "no shown or invalid counts")
    if rule == "forbidden":
        need(not w, "withholding forbidden")
        rule = "split"
    lower, shown, worst = (h, n), (h, n - w), (h + w, n)
    options = {
        "delivered_floor": (lower, None),
        "shown_upper": (None, shown),
        "worst_upper": (None, worst),
        "worst_band": (lower, worst),
        "split": (lower, shown),
        "shown_only": (shown, shown),
    }
    need(rule in options, "Missing withheld rule")
    return options[rule]
