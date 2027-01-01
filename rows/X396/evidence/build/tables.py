from pathlib import Path
import csv

folder = Path("base/tests/canonical/msm_cumulative_bound")
for name in ("summary.csv", "properties.csv", "performance-tests.csv", "equivalence.csv"):
    table = folder / name
    if table.exists():
        with table.open(encoding="utf-8-sig", newline="") as f:
            print(name, sum(1 for row in csv.DictReader(f)))
    else:
        print(name, "absent")
