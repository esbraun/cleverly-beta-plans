"""Read committed gates, without executing a registered study."""
import csv
from pathlib import Path
import random
import sys

random.seed(1912)
root = Path(sys.argv[1]) / "tests" / "canonical"
def read(study):
    with (root / ("adaptive_tmle_" + study) / "performance-tests.csv").open() as file:
        return list(csv.DictReader(file))

gated = [float(r["coverage"]) for r in read("trial") if r["reported"] == "False"]
print("Study A prose 0.931 to 0.953 vs", len(gated), "gated rows", min(gated), max(gated))
s = next(r for r in read("selective") if r["scenario"] == "s6_cv")
print("Study A limitations say no S6 result. S6 CV replicates, coverage, bias CI upper, margin, passed:",
      s["replicates"], s["coverage"], s["bias_ci_upper"], s["bias_margin"], s["passed"])
