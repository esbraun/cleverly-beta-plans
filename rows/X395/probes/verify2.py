"""Check key coverage and rejudge the moved families on the original denominator."""

from pathlib import Path
from collections import defaultdict
import csv, json

import pandas as pd
import pyarrow.parquet as pq
from tests.studies.evidence.property_verdicts import bias_role_verdicts

home = Path(__file__).resolve().parent
root = home.parents[3] / "tmle/tests/canonical"
assert root.is_dir()
files = {11: "composite_tmle_targets", 12: "missingness_tilt_inference", 16: "riesz_point"}
codes = list(csv.DictReader((home / "inventory2.csv").open()))
for i, name in files.items():
    batches = defaultdict(list)
    for suffix in (11, -11) if i == 11 else (i,):
        for line in (home / f"refit{suffix}.jsonl").read_text().splitlines():
            b = json.loads(line)
            assert b["last"] - b["first"] + 1 == b["n"]
            batches[b["group"]].append(b)
    for g, group in batches.items():
        assert [b["first"] for b in group] == [0] + [b["last"] + 1 for b in group[:-1]]
    folder = root / name
    for prop in [False, True]:
        path = folder / ("property-replicates.parquet" if prop else "replicates.parquet")
        cols = ["property", "cell"] if prop else ["scenario", "estimand"]
        counts = defaultdict(list)
        for batch in pq.ParquetFile(path).iter_batches(
            batch_size=8192, columns=cols + ["replicate"], use_threads=False
        ):
            df = batch.to_pandas(use_threads=False)
            for (a, b), q in df[df[cols[1]].str.contains(r"(?i)(?<![a-z])rr(?![a-z])")].groupby(
                cols
            ):
                counts[a, b].extend(q.replicate)
        rows = 0
        for (a, b), r in counts.items():
            assert sorted(r) == list(range(len(r)))
            if not prop:
                assert len(r) == batches[a][-1]["last"] + 1
            if prop and i == 11:
                assert len(r) == (1600 if a == "corrected_mar_inference" else 10000)
            if prop and i == 16:
                assert len(r) == 3200
            rows += len(r)
        print(name, path.name, len(counts), rows)
        assert rows == int(codes[i]["properties" if prop else "primary"])
    if i == 11:
        assert len(batches) == 12
        assert all(
            v[-1]["last"] + 1 == (1600 if k.startswith("corrected") else 10000)
            for k, v in batches.items()
            if "/" in k
        )
    if i == 16:
        summary = pd.read_csv(folder / "properties.csv")
        cells = set(line.split()[1] for line in (home / "moves.txt").read_text().splitlines()[1:])
        sub = summary[
            summary.cell.isin(cells) & summary.property.isin(["reported", "union_bias"])
        ].copy()
        for col in ["bias_equivalent", "bias_discriminated", "passed"]:
            sub[col] = sub[col].astype("boolean")
        before = sub.passed.copy()
        sub["passed"] = pd.Series(False, index=sub.index, dtype="boolean")
        bias_role_verdicts(sub, families=["union_bias"])
        sub.loc[sub.property == "reported", "passed"] = True
        assert (sub.passed == before).all()
        print(
            sub[["property", "cell", "coverage", "rejection_rate", "passed"]].to_string(index=False)
        )
