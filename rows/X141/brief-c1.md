# X141 C1 runner brief: adaptive TMLE studies with the dense equivalence hook

Status: DRAFT. Do not run until this line reads "READY" with the final commit filled in (the run
waits for implementation review 2 and the C1 design re-review, plan section 5).

## Placement

| option | estimate |
| --- | --- |
| cloud | no `--shard` in these drivers, so one runner per study on 4 cores: about 28 h (trial) and 92 h (selective) from the run logs' 110 and 370 CPU hours plus the reference (about 10%). Both exceed the 24 h runner limit. |
| local (16 cores) | trial about 7.5 h, selective about 25 h (the studies' own last local runs, 24,739 s and 83,323 s, plus the reference), run one after the other. |

Choice: **local**, queue items 69 (trial) and 70 (selective), trial first.

## What runs

The two registered studies `adaptive-tmle-trial` and `adaptive-tmle-selective`, declared runs at
their declared budgets, through `tests/canonical/atmle_equivalence.py`. It runs the study's own
`regenerate.py` and, inside every replicate, also computes every `select_working_model` and
`WorkingDictionary.fit` call with the dense `bcf54f01` code and records the comparison. The hook
returns the candidate's results, so the study's values are the candidate's.

- Repository: cleverly-tmle, **frozen run branch `claude/x141-c1-run`** at commit `<FINAL>`. The
  row thread never moves this branch. Never fetch, pull or reset during the run or on relaunch.
- Checkout: a new worktree `C:\Users\erics\Documents\Projects\cleverly-tmle-x141-c1`, created
  from the main local checkout.
- Interpreter: the venv the committed runs used,
  `C:\Users\erics\Documents\Projects\cleverly-tmle-beta-x90\.venv\Scripts\python.exe` (its
  installed-distributions sha256 `a7b2289e…` is in the committed `run.log`), with
  `PYTHONPATH` set to the worktree's `src`. The check below must print the worktree's
  `src\cleverly\__init__.py`. If it does not, stop and report to the X141 thread; do not
  install anything.
- Environment: `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS`, `MKL_NUM_THREADS`,
  `VECLIB_MAXIMUM_THREADS`, `NUMEXPR_NUM_THREADS` all `1` (the declared-run guard refuses
  otherwise). Jobs: 16.
- Power: set the laptop to never sleep while plugged in for the whole run (about 33 h).
- Scratch: `C:\Users\erics\Documents\x141-c1\` (records `$R`, outputs `$O`, logs, summaries),
  the worktree, and the driver's run scratch
  `%LOCALAPPDATA%\cleverly\runs\adaptive-tmle-trial\<key12>` and
  `%LOCALAPPDATA%\cleverly\runs\adaptive-tmle-selective\<key12>`. All are deleted at the end
  (last section).

## Sequence

Windows PowerShell, one block at a time. Logs and summaries are written outside `$O` (a declared
run refuses a non-empty `--output`).

**1. Set up (once).**

```powershell
cd C:\Users\erics\Documents\Projects\cleverly-tmle
git fetch origin claude/x141-c1-run
git worktree add C:\Users\erics\Documents\Projects\cleverly-tmle-x141-c1 -b claude/x141-c1-run --track origin/claude/x141-c1-run
cd C:\Users\erics\Documents\Projects\cleverly-tmle-x141-c1
git rev-parse HEAD   # must print <FINAL>
$PY = "C:\Users\erics\Documents\Projects\cleverly-tmle-beta-x90\.venv\Scripts\python.exe"
$env:PYTHONPATH = "C:\Users\erics\Documents\Projects\cleverly-tmle-x141-c1\src"
$env:OMP_NUM_THREADS=1; $env:OPENBLAS_NUM_THREADS=1; $env:MKL_NUM_THREADS=1; $env:VECLIB_MAXIMUM_THREADS=1; $env:NUMEXPR_NUM_THREADS=1
& $PY -c "import cleverly; print(cleverly.__file__)"   # must be under the worktree's src
New-Item -ItemType Directory C:\Users\erics\Documents\x141-c1 | Out-Null
$D = "C:\Users\erics\Documents\x141-c1"
```

Every later block assumes `$PY`, `$D`, `PYTHONPATH` and the five thread variables are set, and
runs from the worktree. Set them again in a new shell.

**2. Trial, first launch (with `--fresh`, this once only).**

```powershell
$R = "$D\trial-records"; $O = "$D\trial-out"
& $PY -m tests.canonical.atmle_equivalence run trial --record $R --output $O --jobs 16 --fresh *> "$D\trial.stdout.log"
```

Expected end: exit code 0 and `copied N files`. The first `run scratch:` line in the log must not
be followed by a "resumed from" note.

**3. Trial summary.**

```powershell
& $PY -m tests.canonical.atmle_equivalence summarize trial $R --output "$D\trial-summary.json"
```

`"complete": true` needs `"replicates": 47600`. If it is incomplete, report it; do not rerun.

**4. Push the trial results** (section "Where results go"), then **clean the tree** before the
selective launch, because the trial's declared copy wrote into the worktree:

```powershell
git checkout -- tests/canonical/
git clean -fd tests/canonical/adaptive_tmle_trial
git status --porcelain   # must print nothing
```

**5. Selective, first launch (with `--fresh`, this once only).**

```powershell
$R = "$D\selective-records"; $O = "$D\selective-out"
& $PY -m tests.canonical.atmle_equivalence run selective --record $R --output $O --jobs 16 --fresh *> "$D\selective.stdout.log"
```

**Expected end: exit code 1**, after `copied N files`, with a `control verdicts` or `s6_cv`
performance failure. The committed run ended the same way: `s6_cv` fails its bias leg and is
accepted by exception. Do not rerun. Any other error is a failure to report.

**6. Selective summary**, as in 3, with `selective`, `$D\selective-summary.json`; complete
needs `"replicates": 4800`. Then push (next section) and clean the tree as in 4 with
`adaptive_tmle_selective`.

## Checkpoints, progress and restarts

- The replication driver checkpoints every finished replicate in its run scratch on the laptop.
- Rate check, every 30 minutes, one line:
  `(Get-ChildItem $R\*.jsonl | Get-Content | Measure-Object -Line).Lines` replicates so far.
  Trial expects about 105 a minute (47,600 in about 7.5 h); selective about 3 a minute (4,800
  in about 25 h). Tell the X141 thread when the rate is more than 50% slower.
- Every hour, run the summary command of step 3 (or 6) to `$D\<study>-summary-partial.json` and
  push it to the plans branch (next section), so a successor sees progress.
- **Relaunch after a stop**, same shell setup as step 1, no fetch, no reset:
  1. `git rev-parse HEAD` must still print `<FINAL>`.
  2. Move any untracked files the run wrote under `tests/canonical/` out of the tree, run
     `git checkout -- tests/canonical/`, and check `git status --porcelain` prints nothing.
  3. Empty `$O` (keep `$R`).
  4. Run the same command as the first launch **without `--fresh`**, with the same `$R`. The log
     must say it resumed from the run scratch. `summarize` keeps each replicate's latest line.

## Where results go

Plans repository, branch `claude/project-thread-dy0om6`, under `rows/X141/c1/<study>/`, through
the row's open plans PR (runner threads may push there):

- `summary.json` (from `$D\<study>-summary.json`);
- the records, gzipped (about 140 MB raw for trial):
  `& $PY -c "import gzip,shutil,sys; [shutil.copyfileobj(open(f,'rb'), gzip.open(f+'.gz','wb')) for f in sys.argv[1:]]" (Get-ChildItem $R\*.jsonl).FullName`,
  then the `*.jsonl.gz` files, and `$R\mismatch\` if it exists;
- `run.log` and `manifest.json` from `$O`;
- the last 200 lines of the stdout log: `Get-Content "$D\<study>.stdout.log" -Tail 200`.

Do not commit or change anything in the code worktree. Report to the X141 thread with the
summary's `complete`, `replicates`, `replicates_failed`, `replicates_mismatched`,
`largest_coef_relative`, `largest_value_relative`, `solver_paths` and the wall time.

## Cleanup

After both studies are pushed and the X141 thread confirms receipt: remove the worktree
(`git worktree remove C:\Users\erics\Documents\Projects\cleverly-tmle-x141-c1`), and delete
`C:\Users\erics\Documents\x141-c1\` and both
`%LOCALAPPDATA%\cleverly\runs\adaptive-tmle-*\<key12>` folders named in the run logs.
