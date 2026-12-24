# X310 runner brief 7: eleven repeats of the two-fold split for `SequentialDR` and `LongitudinalIPSI`

Rev 1, 2026-12-24. Study `two-fold-single-split`, conditional stage, second part. [Brief 6](runner-brief-6.md) runs beside it on Google.
The declaration runs this stage for an estimator whose two-fold outcome is "K defect": one fit with two folds and `repeats=11` on the first-look draws.

**Runner:** the laptop thread, through the local Study queue. Run-only.

**Rules.**
- Never change code, thresholds, seeds, cells, draw counts, tests or artifacts. Never rerun anything to
  change a result.
- You may commit the files this run writes and push them to the checkpoint branch, without a further
  OK. Nothing else is committed and no PR is opened.
- Do not read the verdicts. The row thread runs the `read` stage.
- Report to the thread "Build two-fold coverage study (X310)" when the run finishes or stops for good. Send nothing about checkpoints.
- Both repos are public: put no credentials, account details, user names, home paths or other personal details in a commit or a log.

**PIN.** cleverly-tmle branch `claude/x310-run-2`, commit `feec0717c49d73530bb4b739d3d995f65c5f2300`.
Nobody pushes to that branch.

**Checkpoint branch.** plans `claude/x310-repeat-ckpt`, which exists, folder `ckpt/x310-repeat/laptop/`.

## Placement

**Local Study queue** (guide/studies.md, "Where a study runs", option 2).

| cell | draws | CPU-h at eleven times the measured two-fold fit |
| --- | --- | --- |
| `sdr:cs`, `ipsi:cs` | 12,000 each | 5 |
| `sdr:ad` | 5,000 | 210 |
| `ipsi:ad` | 4,000 | 192 |
| **total** | | **about 407** |

About 26 hours on 16 cores if a core does what a cloud core does; the smoke below gives the laptop's own rate. Four cloud sessions
would need 26 hours each, over the 24-hour limit, and cloud places are short. No Google slot is free, because brief 6 uses all three.

## Setup

In a lean worktree of cleverly-tmle, with its own `.venv`, on the branch `claude/x310-run-2` tracking its upstream:

```powershell
uv sync --locked --python 3.13 --extra dev --extra study
git rev-parse HEAD '@{u}'
git status --short
git ls-files --eol uv.lock
$env:PYTHONPATH = "src;."
foreach ($v in "OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","VECLIB_MAXIMUM_THREADS","NUMEXPR_NUM_THREADS") { Set-Item "env:$v" 1 }
.venv\Scripts\python.exe -c "import catboost, cleverly, sklearn; print(cleverly.__file__, cleverly.__version__, sklearn.__version__, catboost.__version__)"
```

Both hashes must be the pinned commit, `git status` must print nothing, `uv.lock` must read `w/lf`, `cleverly` must come from this worktree's `src`, and the
versions must be `0.2.11 1.9.1 1.2.10`. Anything else is a **STOP**: report it and do not run. In a sparse worktree, `src`, `tests` and
`uv.lock` must be checked out.

The reading is `rows/X310/readings/stage-2.json` on plans `main`, checked out with LF line endings. Below, `$READING` is its path and `$OUT` a new
folder outside both repos.

## Check that Windows reproduces a cloud chunk

The other rows of this study were drawn on Linux. Before the run, draw one smoke and send nothing but its result to the row thread:

```powershell
.venv\Scripts\python.exe -m tests.studies.two_fold_run draw --stream smoke --cells sdr:ad,ipsi:ad --draws 2 --output "$OUT-smoke" --jobs 2
.venv\Scripts\python.exe -c "import glob, pandas as pd, sys; d = pd.concat(map(pd.read_parquet, sorted(glob.glob(sys.argv[1] + '/chunks/*.parquet')))); d = d[d.estimand == d.groupby('cell').estimand.transform('first')]; print(d[['cell','draw','folds','split','psi','se','seconds']].to_string(float_format='%.8f'))" "$OUT-smoke"
```

`psi` and `se` must agree with [the cloud values](readings/smoke-values.md) to 6 decimals. If they do not, **STOP** and send the table. If they do, go on.

## Run

```powershell
.venv\Scripts\python.exe -m tests.studies.two_fold_run draw --stream conditional --cells sdr:cs,ipsi:cs,sdr:ad,ipsi:ad --reading $READING --output $OUT --jobs 16
```

Start it detached, with its log outside `$OUT`, because the driver refuses an output that holds anything it did not write.

- The run has 996 chunks: 96 of 250 draws and 900 of 10 draws. `$OUT/done.json` is written last.
- Checkpoint at least hourly: copy `run.json`, `done.json` and `chunks/*.parquet` (no `*.partial`) to `ckpt/x310-repeat/laptop/`, `git add -f`, commit and push.
- An `sdr:ad` chunk should take about 1,510 CPU-seconds and an `ipsi:ad` chunk about 1,730 at the cloud rate. If the run would take more than 40 hours, tell
  the row thread and keep running.
- After a restart, give the same command on the same `$OUT`. A chunk that exists is never refitted.
- A log line that starts with `UNEXPECTED` is an error that the driver recorded and went past. Do not stop. Send the row thread the first such line
  at once, and list the others in the final report.
- A line that starts with `refused:`, or a Python traceback, is a **STOP**: report it with the last 30 log lines and do not relaunch.

## Finish

Push the last checkpoint, check that the branch holds `run.json`, `done.json` and 996 parquet files, and report the commit, the wall time and
the CPU-hours. Then remove the worktree and the scratch folders you made.
