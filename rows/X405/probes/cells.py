"""Inventory each learned cell, including cells without a fit in the probes."""

import csv
from collections import defaultdict
from pathlib import Path

here = Path(__file__).parent
keys = defaultdict(set)


def rows(name):
    with (here / name).open() as f:
        yield from csv.DictReader(f)


a = list(rows("attacks.csv"))
# attack.py iterates R and then F. Settled is the first F draw.
split = next(i for i, row in enumerate(a) if row["setting"] == "settled")
for i, row in enumerate(a):
    keys["R" if i < split else "F", row["setting"]].add(int(row["i"]))
for row in rows("extremes.csv"):
    keys["R" if row["setting"] == "small_constant_effect" else "F", row["setting"]].add(
        int(row["i"])
    )
with (here / "cells.csv").open("w", newline="") as f:
    writer = csv.writer(f, lineterminator="\n")
    writer.writerow(["study", "property", "cell", "role", "committed", "keys_probed"])
    for tag, name in [("F", "fold_covariance"), ("R", "optimal_regret")]:
        path = Path("tmle/tests/canonical") / ("learned_rule_" + name)
        for row in csv.DictReader((path / "properties.csv").open()):
            setting = row["cell"].split("__")[0]
            writer.writerow(
                [
                    tag,
                    row["property"],
                    row["cell"],
                    row["role"],
                    row["replicates"],
                    len(keys[tag, setting]),
                ]
            )
        for row in csv.DictReader((path / "performance-tests.csv").open()):
            writer.writerow(
                [tag, "primary", row["estimand"], "primary", row["replicates"], 0]
            )
