"""Prioritize warnings, then search regret prefix by absolute contrast. Enrichment, never a denominator for constant effect."""

import csv
import time
import warnings
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq
from tests.studies import learned_rule_fold_covariance_properties as f
from tests.studies import learned_rule_optimal_regret_properties as r

out = Path(__file__).with_name("extremes.csv")
if not out.exists():
    out.write_text("setting,i,sample,fold,cpu,held,covered\n", newline="")
for m, name, n in [(r, "small_constant_effect", 328), (f, "constant_effect", 100000)]:
    q = pq.ParquetFile(m.STUDY.artifact("property-replicates.parquet"))
    rows = []
    for b in q.iter_batches(use_threads=False):
        x = b.to_pandas()
        rows.append(
            x[
                (x.cell.str.startswith(name + "__"))
                & (x.replicate < n)
                & (x.property != "contrast_calls")
            ]
        )
    base = pd.concat(rows)
    print(name, base.groupby("cell").covered.sum())
    sample_rows = base.loc[
        (base.cell == name + "__all") & ((base.solver_warnings > 0) | (m is r))
    ]
    suffix = m.suffixes(m.STUDY)["fit", name]
    seen = {
        int(x["i"]): x["held"]
        for x in csv.DictReader(out.open())
        if x["setting"] == name
    }
    original = m.law.reading

    def read(e, *args, original=original):
        if e.inference == "separated_score_plugin":
            return None
        return original(e, *args)

    m.law.reading = read
    for i in (
        sample_rows.sort_values("estimate", key=abs)
        .sort_values("solver_warnings", ascending=False, kind="stable")
        .replicate
    ):
        if sum(bool(x) for x in seen.values()) >= (4 if m is r else 1):
            break
        if i in seen:
            continue
        sample, fold = (
            m.stream_seed(m.STUDY, s, "fit", name, i, *suffix)
            for s in ("property_sample", "fold_partition")
        )
        cell = m.law.CELLS[name]
        start = time.process_time()
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            fit = m.law.measured(cell, m.law.draw(cell, sample), fold)
        held = " ".join(k for k, v in fit.readings.items() if v is None)
        hits = " ".join(
            x.cell.split("__")[1]
            for x in base[base.replicate == i].itertuples()
            if x.covered
        )
        seen[i] = held
        with out.open("a", newline="") as file:
            csv.writer(file, lineterminator="\n").writerow(
                [
                    name,
                    i,
                    sample,
                    fold,
                    round(time.process_time() - start, 4),
                    held,
                    hits,
                ]
            )
