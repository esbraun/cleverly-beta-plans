"""Sensitivity at declared R. Hold committed hit count, scale observed losses."""

from pathlib import Path

import pandas as pd
from tests.studies.evidence.inference import clopper_pearson

here = Path(__file__).parent
base = pd.read_csv("tmle/tests/canonical/learned_rule_fold_covariance/properties.csv")


def ci(h, n):
    return clopper_pearson(h, n, confidence_level=0.99).low


out = []
for kind in ("screen", "per-tag"):
    table = pd.read_csv(here / (kind + ".csv"))
    for a in table.merge(base, on="cell", suffixes=("", "_base")).itertuples():
        if not a.held or a.role == "diagnostic" or a.family != a.property:
            continue
        n = a.replicates
        h = round(n * a.coverage)
        lost = round(n * (a.old - a.hits) / a.n)
        missing = round(n * a.held / a.n)
        out.append(
            [
                kind,
                a.cell,
                n,
                h,
                missing,
                lost,
                (h - lost) / n,
                ci(h - lost, n),
                (h - lost) / (n - missing),
                ci(h - lost, n - missing),
            ]
        )
pd.DataFrame(
    out,
    columns=[
        "mask",
        "cell",
        "R",
        "old",
        "held",
        "lost",
        "all",
        "all_lo",
        "shown",
        "shown_lo",
    ],
).to_csv(here / "projection.csv", index=False, float_format="%.6f", lineterminator="\n")
