"""Property-phase smoke: budget 3 per set under a checkpoint root, summarize, then resume."""

import os
import sys
import time
from pathlib import Path

for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[v] = "1"
sys.path.insert(0, "/home/claude/cleverly-tmle")
import pandas as pd  # noqa: E402

from tests.studies import longitudinal_repeated_crossfit_properties as p  # noqa: E402
from tests.studies.evidence import replication  # noqa: E402

root = Path("/home/claude/cleverly-beta-plans/_x46/study/props_smoke_ckpt")
budget = int(sys.argv[1]) if len(sys.argv) > 1 else 3
t0 = time.time()
with replication.checkpoints(root):
    rows = p.generate_property_rows(n_jobs=2, budget=budget)
t1 = time.time()
print(f"first pass {t1 - t0:.0f}s rows {len(rows)}", flush=True)
summary = p.summarize_properties(rows)
pd.set_option("display.width", 250, "display.max_columns", 30, "display.max_rows", 200)
print(summary[["property", "cell", "role", "passed", "property_passed"]].to_string(), flush=True)
with replication.checkpoints(root):
    again = p.generate_property_rows(n_jobs=2, budget=budget)
print(f"resume pass {time.time() - t1:.0f}s identical {again.equals(rows)}", flush=True)
rows.to_csv("/home/claude/cleverly-beta-plans/_x46/study/props_smoke_rows.csv.gz", index=False)
