"""Run the real committed test on isolated copies. Never call a sampler."""
import ast
import csv
import hashlib
import json
import shutil
import tempfile
from pathlib import Path

import pandas as pd
from tests.unit import test_static_arm_rr_interval_design as test

name = "static_arm_rr_interval"
base = Path("tmle/tests/canonical") / name
root = Path(tempfile.mkdtemp(dir="scratch")).resolve()
test.__file__ = str(root / "unit" / "design.py")
copy = root / "canonical" / name
copy.mkdir(parents=True)
csvfile = copy / "verdicts.csv"
archive = copy / "rows.parquet"
manifest = copy / "run.json"


def check(edit):
    for f in ("rows.parquet", "verdicts.csv", "run.json"):
        shutil.copyfile(base / f, copy / f)
    with csvfile.open(newline="") as f:
        data = list(csv.DictReader(f))
    v = data[0]
    run = json.loads(manifest.read_text())
    if edit == "count":
        v["hits"] = "3856"
    elif edit == "rounded coverage":
        v["coverage"] = "0.964"
    elif edit == "conditional to 9 decimals":
        v["conditional"] = format(float(v["conditional"]), ".9f")
    elif edit == "verdict":
        v["passed"] = "False"
    elif edit == "failure reason":
        v["failed"] = "coverage"
    elif edit == "two swapped cells":
        data[0], data[1] = data[1], data[0]
    elif edit == "two swapped roles":
        v["role"], data[1]["role"] = "2", "1"
    elif edit == "deleted column":
        for d in data:
            del d["rr_factor"]
    elif edit in ("labels", "statuses", "coverage_by_label"):
        mapping = ast.literal_eval(v[edit])
        mapping[next(iter(mapping))] -= .01 if edit == "coverage_by_label" else 1
        v[edit] = str(mapping)
    elif edit == "bad hash":
        run["rows_sha256"] = "0"*64
    elif edit == "seed root":
        run["seed_root"] = 0
    elif edit == "commit":
        run["commit"] = "0"*40
    elif edit.startswith("row"):
        rows = pd.read_parquet(archive)
        if "drop" in edit:
            rows = rows.drop(columns=["old_high"])
        elif "flag" in edit:
            rows.loc[0, "reject"] = 0
        elif "gap" in edit:
            rows = rows.iloc[1:]
        elif "duplicate" in edit:
            rows.loc[0, "i"] = 2
        else:
            rows.loc[0, "low"] = 2.0
        rows.to_parquet(archive, index=False)
        if "rehash" in edit:
            run["rows_sha256"] = hashlib.sha256(archive.read_bytes()).hexdigest()
    else:
        assert edit == "baseline"
    if edit != "baseline":
        with csvfile.open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(data[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(data)
        manifest.write_text(json.dumps(run))
    try:
        test.test_committed_verdicts()
    except (AssertionError, ValueError) as exc:
        print(edit, "caught", type(exc).__name__)
        assert edit != "baseline"
        return
    print(edit, "passed")


for case in ("baseline", "count", "rounded coverage", "conditional to 9 decimals", "verdict",
             "failure reason", "two swapped cells", "two swapped roles", "deleted column",
             "labels", "statuses", "coverage_by_label", "bad hash", "seed root", "commit",
             "row endpoint", "row flag rehash", "row gap rehash", "row duplicate rehash",
             "row endpoint rehash", "row drop old_high rehash"):
    check(case)

# Exercise the failure branch on an existing ordinary hit without calling fit.
d = pd.read_parquet(base / "rows.parquet")
j = d[(d.law == "ordinary") & (d.role == 1) & (d.covered == 1)].index[0]
d.loc[j, ["status", "label"]] = ["RuntimeError", "failed"]
d.loc[j, ["shown", "covered", "base", "above", "below", "switched", "reject"]] = 0
d.loc[j, ["low", "high", "old_low", "old_high", "log_factor", "rr_factor"]] = float("nan")
record = test.s.score(d).set_index(["law", "role"]).loc[("ordinary", 1)]
assert record.labels["failed"] == record.statuses["RuntimeError"] == 1
assert record.shown == 3973 and record.lost == record.exposure == 27
assert record.hits == 3864 and record.coverage == 3864/4000
assert record.conditional == 3864/3973 and (record.above, record.below) == (108, 1)
print("Synthetic failed fit counted as a loss and miss, neither tail")
