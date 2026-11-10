# Runner brief: EP learner studies (P1 PR-b)

Owner thread: "Ship EP learner, the first CATE model" (r45xys). Report back to it with `message_thread`.
Three studies, one per run-only thread: `ep_cate`, `ep_crr`, `ep_assessment`.

## Setup
- Repo `esbraun/cleverly-tmle`, branch `claude/p1-prb`, commit `2172efe5`. Clean tree, HEAD equal to its upstream at run start.
- Install the repo venv per README (`dev` extra). Do not run the full test suite.
- Export for every command: `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1`. Use `nproc --all` for jobs.
- No R and no container: the hte3 comparators are declared pending.

## 1. Smoke (minutes; must exit 0 and fill every declared cell)
Save as a script outside the repo and run `python smoke.py <study> 4 1 $(nproc --all)`:
```
import sys, functools, importlib
from pathlib import Path
REPO = "<path to cleverly-tmle checkout>"
sys.path[:0] = [REPO + "/src", REPO]
name, R, budget, jobs = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
S = Path("<scratch outside repo>") / name
S.mkdir(parents=True, exist_ok=True)
study = importlib.import_module(f"tests.studies.{name}")
props = importlib.import_module(f"tests.studies.{name}_properties")
props.generate_property_rows = functools.partial(props.generate_property_rows, budget=budget)
study.PRIMARY_REPLICATES = R
from tests.canonical.regenerate import main
sys.argv = ["regenerate", "--output", str(S / "out"), "--jobs", jobs, "--cache", str(S / "cache"), "--allow-failures", "--fresh"]
main(study, props, here=S / "here")
```

## 2. Declared run
```
python -m tests.canonical.<study>.regenerate --output <empty dir outside repo> --jobs $(nproc --all)
```
No other flags. Run in the background; record the scratch and checkpoint paths the driver prints.

| study | CPU-h | wall on 4 vCPU | wall on 16 vCPU |
| --- | --- | --- | --- |
| ep_cate | about 89 | about 22-25 h | about 5.6 h |
| ep_crr | about 37 | about 9 h | about 2.3 h |
| ep_assessment | about 33 | about 8.3 h | about 2.1 h |

- Crash or container reclaim: re-run with a new empty `--output` and no `--fresh`; it resumes from the kept checkpoints.
- Gated verdict failure: the record is still copied, then the run raises. Report it; do not re-run and do not edit any declaration, replicate count, law, margin or seed. The red-cell readings are in each `regenerate.py` docstring; quote the relevant one.

## 3. Commit
Commit only what the guard copies into `tests/canonical/<study>/` (parquet/CSV artifacts, `manifest.json`, run log, failure files if written). Other commits (docs) may land on `claude/p1-prb` meanwhile: `git pull --no-rebase origin claude/p1-prb` before pushing; push without force. Do not open a PR.

## 4. Report to the owner thread
Commit hash, wall time, verdict lines from the run log, any red rows verbatim, failure counts.
