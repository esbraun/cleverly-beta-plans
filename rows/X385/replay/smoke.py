"""Selected declared draws, including the refused primary reader. No registered study dispatch."""

import json
import sqlite3
import sys
import time
import traceback
from pathlib import Path

import inject

on = sys.argv[1] == "on"
if on:
    inject.install()
import cleverly

print(Path(cleverly.__file__).resolve().parents[2].name + "/src/cleverly/__init__.py")
import worker

inject.observe(on)
db = sqlite3.connect(sys.argv[2])
db.execute("create table if not exists draws(id text primary key,data text)")
studies = sys.argv[3:] or [
    "learned-rule-fold-covariance",
    "default-simultaneous-bands",
    "longitudinal-repeated-sdr",
    "learned-regimen-fold-covariance",
    "thin-node-supplement",
    "learned-rule-arms",
    "canonical-stratified-incremental-msm",
    "cross-fitted-longitudinal-msm",
    "sequential-baselines",
    "replicate-thin-projections",
    "longitudinal-incremental",
    "hazard-msm",
]
failed = []
for s in studies:
    a, b = {
        "learned-rule-fold-covariance": (23, 24),
        "default-simultaneous-bands": (1082, 1083),
        "longitudinal-repeated-sdr": (8, 95),
    }.get(s, (0, 2))
    try:
        worker.run(s, a, b, on, db, True)
        worker.run(s, a, b, on, db, True)
    except Exception:  # noqa: BLE001 - record the study error
        traceback.print_exc()
        failed.append(s)
if len(sys.argv) == 3:
    from tests.studies import five_fold_cvtmle_properties as five

    for i in range(2):
        k = (i, five.BAND_REPLICATES, five.band_seed(i))
        assert len(five._fit_band(k, five._draw_band(k))) == 2
    print("five_fold_cvtmle outside, two static bands")
    root = Path(cleverly.__file__).resolve().parents[2] / "tests/canonical/two_fold"
    for i in (1, 2):
        assert (root / f"round-{i}").is_dir()
    print(
        "two_fold outside, sizing rounds only",
        json.loads((root / "sizing.json").read_text())["simulations"],
    )
for (data,) in db.execute("select data from draws"):
    r = json.loads(data)
    if r["study"] == "learned-rule-fold-covariance":
        assert r["index"] == 23 and r["flag"] and r["pair"]
        assert r["on"]["withheld"] == {
            "name": "ey_learned_rule[learned rule]",
            "status": "constant_arm_cell_plugin",
        }
        assert not r["on"]["rows"] and "failure" not in r["on"]
        if not on:
            assert r["off"]["rows"] and "failure" not in r["off"]
            assert r["off"]["sample_seeds"] == r["on"]["sample_seeds"]
        print("DRAW 23", r)
    if r["study"] == "default-simultaneous-bands":
        print(r)
db.close()
print("cpu", time.process_time(), "failures", failed)
assert not failed
