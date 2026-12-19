"""B3 deterministic transcription check. No estimator or simulation is run."""
import csv
import hashlib
import io
import json
from pathlib import Path
import random
import subprocess
import sys

random.seed(19)
SOURCE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/workspace/cleverly-tmle")
PIN = "e42b72ba6b8aea7dde178f4c02ab8eb85654a62e"


def git(*args):
    return subprocess.check_output(["git", "-C", str(SOURCE), *args])


assert git("rev-parse", "HEAD").decode().strip() == PIN


def read(path):
    return git("show", PIN + ":" + path)


def lines(path, *positions):
    data = read(path).decode().splitlines()
    for i in positions:
        print(f"{path}:{i}  {data[i-1]}")


def study(name):
    base = "tests/canonical/adaptive_tmle_" + name + "/"
    manifest = json.loads(read(base + "manifest.json"))
    print(name, "expected run from manifest", manifest["generated_with"]["subject"]["cleverly_commit"])
    lines(base + "run.log", 3)
    tables = {}
    for file in ("performance-tests.csv", "controls.csv", "replicates.parquet"):
        data = read(base + file)
        digest = hashlib.sha256(data).hexdigest()
        assert digest == manifest["sha256"][file], file
        if file.endswith(".csv"):
            tables[file] = list(csv.DictReader(io.StringIO(data.decode())))
    print("Verified both CSVs and replicate file against manifest")
    return tables["performance-tests.csv"], tables["controls.csv"]


ref = "docs/technical-reference/"
page = ref + "method-evidence/adaptive-tmle-trial.md"
a, controls = study("trial")
gated = sorted((float(r["coverage"]), r["scenario"]) for r in a if r["reported"] == "False")
assert len(gated) == 16 and all(r["replicates"] == "2800" for r in a)
print("Expected gated endpoints", gated[0], gated[-1], "including b1y would change minimum to",
      min(float(r["coverage"]) for r in a))
print("Expected controls by host", [(r["control"], round(float(r["value"]), 4))
                                   for r in controls if r["statistic"] == "coverage"])
print("Observed in Study A and technical guide")
lines(page, 17, 71, 85, 86, 87, 219)
lines(ref + "adaptive-tmle.md", 649, 651, 656)
s, _ = study("selective")
for r in s:
    print("Expected S6", *(r[k] for k in ("scenario", "replicates", "coverage", "bias_ci_upper",
                                           "bias_margin", "bias_equivalent", "passed")))
print("Observed in the dedicated S6 record")
lines(ref + "method-evidence/adaptive-tmle-selective.md", 57, 58, 59)
lines("tests/studies/evidence/red_cells.py", 187, 198, 201)
