"""In-memory edits, from the parent of tmle with tmle and tmle/src on PYTHONPATH."""

from pathlib import Path
from dataclasses import replace
from unittest.mock import patch
import ast
import pandas as pd
from tests.unit import test_policy_ratio_interval_design as design
from tests.unit import test_policy_ratio_interval as regression
from tests.unit import test_recorded_before as pins
from cleverly.inference import results

root = Path("tmle/tests/canonical/policy_ratio_interval")
rows = pd.read_parquet(root / "rows.parquet")
v = pd.read_csv(root / "verdicts.csv")


def try_edit(name, check):
    try:
        check()
    except (AssertionError, ValueError) as exc:
        print(name, "caught", type(exc).__name__, str(exc)[:60])
    else:
        print(name, "missed")


def run(name, record=v, data=rows):
    with (
        patch.object(pd, "read_csv", return_value=record),
        patch.object(pd, "read_parquet", return_value=data),
    ):
        try_edit(name, design.test_committed_verdicts)


design.test_committed_verdicts()
for col, value in [
    ("eligible", 3999),
    ("coverage", 0.980),
    ("passed", False),
    ("labels", "{'experimental': 3999}"),
    ("checks", "{}"),
]:
    z = v.copy()
    z.loc[0, col] = value
    run(col, z)
z = v.copy()
z.loc[[0, 1], "cell"] = z.loc[[1, 0], "cell"].to_numpy()
run("swap cells", z)
run("drop coverage", v.drop(columns="coverage"))
z = v.copy()
z.loc[z.cell.eq("incremental_plain") & z.read.eq("total"), "coverage_by_label"] = "{}"
run("subgroup coverage", z)
for col in ["covered", "estimate", "index"]:
    data = rows.copy(deep=False)
    data.loc[0, col] = (
        1 - data.loc[0, col] if col == "covered" else data.loc[0, col] + 1
    )
    run("row " + col, data=data)
data = rows.copy(deep=False)
data.loc[[0, 1], "index"] = [1, 0]
run("swap draw indices", data=data)
entry = next(x for x in pins.ROWS if x.manifest == "mediation_static")
pins.test_a_row_pins_the_committed_manifest(entry)
try_edit(
    "ledger hash",
    lambda: pins.test_a_row_pins_the_committed_manifest(
        replace(entry, sha256="0" * 64)
    ),
)
from tempfile import mkdtemp
from shutil import copyfile
import json

scratch = Path(mkdtemp(dir="tmp"))
folder = scratch / "tests/canonical/policy_ratio_interval"
folder.mkdir(parents=True)
for f in root.iterdir():
    if f.is_file():
        copyfile(f, folder / f.name)
page = Path("docs/technical-reference/policy-ratio-interval.md")
(scratch / page).parent.mkdir(parents=True)
original = (Path("tmle") / page).read_text(encoding="utf8")
(scratch / page).write_text(original.replace("98.0%", "11.0%"), encoding="utf8")
with patch.object(design, "__file__", str(scratch / "tests/unit/design.py")):
    try_edit("page rate", design.test_committed_verdicts)
    (scratch / page).write_text(original, encoding="utf8")
    record = json.loads((folder / "run.json").read_text())
    record["commit"] = "0" * 40
    (folder / "run.json").write_text(json.dumps(record))
    try_edit("run hash", design.test_committed_verdicts)
# OLD is the old ratio_contrast source from 9b71f4c2^, supplied without importing the old package.
regression.test_no_record_reaches_the_record_beneath_the_target_check()
print("current line passed")
source = Path("tmp/old-results.py").read_text(encoding="utf-8-sig")
node = next(
    x
    for x in ast.parse(source).body
    if isinstance(x, ast.FunctionDef) and x.name == "ratio_contrast"
)
namespace = vars(results).copy()
exec(
    "from __future__ import annotations\n" + ast.get_source_segment(source, node),
    namespace,
)
with patch.object(regression, "ratio_contrast", namespace["ratio_contrast"]):
    try:
        regression.test_no_record_reaches_the_record_beneath_the_target_check()
    except AssertionError as exc:
        import traceback

        print("old line failed", traceback.extract_tb(exc.__traceback__)[-1].line)
    else:
        raise RuntimeError("old line passed")
