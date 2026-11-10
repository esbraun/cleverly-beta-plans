# Runner brief: conditional-projection study (P1 PR-a)

Owner thread: "Ship EP learner, the first CATE model" (r45xys). Report back to it with `message_thread`.

## Setup
- Repo `esbraun/cleverly-tmle`, branch `claude/project-thread-r45xys`, commit `00a9c83955e9c046adcff9f27780c375530f8c24`.
- Clean tree, HEAD equal to its upstream. Install the repo venv per README (`dev` extra).
- Export for every command: `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1`.
- Do not run the full test suite.

## 1. Pre-run smoke (about 90 s on 4 cores; must exit 0 and write every artifact)
```
import sys, functools; from pathlib import Path
sys.path.insert(0, "<repo>"); S = Path("<scratch outside repo>")
from tests.studies import conditional_projection as cp
from tests.studies import conditional_projection_properties as cpp
cpp.generate_property_rows = functools.partial(cpp.generate_property_rows, budget=6)
cp.PRIMARY_REPLICATES = 6
from tests.canonical.regenerate import main
sys.argv = ["regenerate", "--output", str(S/"out"), "--jobs", "4", "--cache", str(S/"cache"), "--allow-failures", "--fresh"]
main(cp, cpp, here=S/"here")
```
The shared `--replicates` smoke skips the property phase, so use this one.

## 2. Declared run
```
python -m tests.canonical.conditional_projection.regenerate --output <empty dir outside repo> --jobs $(nproc --all)
```
No other flags. Expected about 50.7 CPU-hours (13-15 h on 4 vCPU, about 3.2 h on 16 cores). Run it in the background and check on it; record the scratch and checkpoint paths the driver prints.
- Crash: re-run with a new empty `--output`; it resumes from checkpoints.
- Gated verdict failure: the record is still copied, then the run raises. Report it; do not re-run and do not edit any declaration, threshold or seed.

## 3. Commit
From `tests/canonical/conditional_projection/`: `replicates.parquet`, `summary.csv`, `equivalence.csv`, `performance-tests.csv`, `property-replicates.parquet`, `properties.csv`, `manifest.json`, `run.log`, and `failures.csv` / `failure-accounting.csv` if written. Commit only these, push to `claude/project-thread-r45xys` (no force), do not open a PR.

## 4. Report to the owner thread
Commit hash, wall time, the verdict lines from `run.log`, any red rows verbatim from `properties.csv` / `performance-tests.csv`, and failure counts.
