"""Use fits.py logs beside this file, from the merge checkout."""
from pathlib import Path
import ast
import csv
import json
from hashlib import sha256

here = Path(__file__).resolve().parent


def read(tree):
    header, *lines = (here / (tree + ".log")).read_text(encoding="utf8").splitlines()
    assert header == "verified " + tree
    return dict(line.split() for line in lines)


main, side, merge = map(read, ["main", "x352", "tmle"])
assert (len(main), len(side), len(merge)) == (10, 27, 39)
assert all(merge[k] == v for k, v in side.items())
print("27/27 X352 development samples identical")
for key, expected in main.items():
    other = key.replace("hazard", "hazard-off")
    assert merge[other] == expected
    if "hazard" not in key:
        print(key, "identical")
    else:
        assert merge[key] != expected
        print(key, "differs with skew rule, identical without it")
for tree in main, merge:
    for key in ("plain", "cluster", "hazard"):
        assert tree[key] == tree[key + "-load"]
print("reload identical in both trees")

folder = Path("tests/canonical/policy_ratio_interval")
meta = json.loads((folder / "run.json").read_text(encoding="utf8"))
assert sha256((folder / "rows.parquet").read_bytes()).hexdigest() == meta["rows_sha256"]
with (folder / "verdicts.csv").open(encoding="utf8", newline="") as f:
    rows = list(csv.DictReader(f))
gated = [r for r in rows if r["passed"]]
checks = [v for row in rows for v in ast.literal_eval(row["checks"].replace("np.True_", "True")).values()]
assert all(checks) and all(r["passed"] == "True" for r in gated)
print("archive SHA256", meta["rows_sha256"])
print("cells", len({r["cell"] for r in rows}), "reads", len(rows), "gated", len(gated),
      "checks", len(checks), "min lower", min(float(r["lower"]) for r in gated))
print("tilt_few denominator", next(r["eligible"] for r in rows if r["cell"] == "tilt_few"))
