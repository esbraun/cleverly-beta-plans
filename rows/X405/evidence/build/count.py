"""Trace changed modules via registry. Count committed rows in streaming batches."""

import csv
from pathlib import Path

import pyarrow.parquet as pq
from tests.studies.evidence.registry import property_record_files, registered

here = Path(__file__).parent
with (here / "counts.csv").open("w", newline="") as file:
    writer = csv.writer(file, lineterminator="\n")
    writer.writerow(
        ["slug", "module", "cells", "files", "route", "primary", "properties"]
    )
    for s in registered():
        paths = [s.artifact(n) for n in property_record_files(s)]
        on = any(
            "learned_rule_fold_covariance" in m or "learned_rule_optimal_regret" in m
            for m in s.modules
        )
        ref = s.slug in {
            "refuter-calibration-longitudinal",
            "refuter-calibration-band",
            "refuter-sampled",
        }
        route = "reader" if on else "encoder unchanged" if ref else "outside"
        if any(m.endswith("few_cluster_arm_means_ltmle.py") for m in s.modules):
            route = "four-fold guard"
        counts = []
        if on or ref:
            for path in [s.artifact("replicates.parquet"), *paths]:
                if not path.exists():
                    counts.append("absent")
                    continue
                f = pq.ParquetFile(path)
                n = 0
                cols = [
                    c
                    for c in [
                        "covered",
                        "ci_lower",
                        "ci_upper",
                        "withheld",
                        "std_error",
                    ]
                    if c in f.schema.names
                ]
                for batch in f.iter_batches(columns=cols, use_threads=False):
                    x = batch.to_pandas()
                    if on:
                        assert x.covered.isin([0, 1]).all() and (x.std_error > 0).all()
                        assert "withheld" not in x
                        assert not x.isna().any().any()
                    n += len(x)
                counts.append(n)
        writer.writerow(
            [
                s.slug,
                s.properties_module.split(".")[-1],
                sum(map(len, s.property_cells.values())),
                "present" if all(p.exists() for p in paths) else "absent",
                route,
                *(counts or [None, None]),
            ]
        )
        file.flush()
rows=list(csv.DictReader((here/"counts.csv").open()))
print(len(rows),sum(int(x["cells"]) for x in rows),sum(x["cells"]=="0" for x in rows))
for x in rows:
    if x["route"]!="outside": print(x["slug"], x["cells"],x["primary"],x["properties"])
