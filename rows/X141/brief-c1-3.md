# X141 C1 runner brief: adaptive TMLE studies with the dense equivalence hook

Status: READY (2026-12-09). Replaces `brief-c1-2.md` only in its run commit: `874e935c` on the
frozen run branch `claude/x141-c1-run-3` is `d1158b62` plus one harness fix. Run as
`python -m`, the hook module was `__main__`, so loky sent `HookedPrimary` to the workers by
value with fresh module globals in every replicate, and each replicate wrapped the previous
replicate's hook again: a worker's n-th replicate ran n dense reference fits per call. That is
why the item 80 launch at `d1158b62` slowed to about 1/16 of the expected rate (reproduced on
Linux in the cloud: 11 core-s per record rising to 44 within 12 minutes; with the fix it stays
at 4 to 5). The study values and records were right; only the time grew. No library or study
code differs from `f05b5fe5`.

**Before step 1a**, stop the item 80 run at `d1158b62` if it is still running (Ctrl+C in its
shell, then check no `python.exe` LokyProcess remains), and discard it: delete
`C:\Users\erics\Documents\x141-c1\` (its records, outputs, logs and the two plans worktrees:
first `git worktree remove --force` them from the plans checkout and `git branch -D x141-c1-row
claude/x141-c1-records` there), the run scratch folder named in its `trial.stdout.log`
(`run scratch:` line) under `%LOCALAPPDATA%\cleverly\runs\adaptive-tmle-trial\`, and the code
worktree (`git worktree remove --force C:\Users\erics\Documents\Projects\cleverly-tmle-x141-c1`,
then `git branch -D claude/x141-c1-run-2`). Nothing from that launch is pushed or reused. Item
81 has not started; it runs at `874e935c` after item 80, as below.

Rate check: with the fix the trial should keep about 105 replicates a minute for the whole run.
Report at once if the 30-minute rate falls by more than half from the first hour's.

## Placement

| option | estimate |
| --- | --- |
| cloud | no `--shard` in these drivers, so one runner per study on 4 cores: about 28 h (trial) and 92 h (selective) from the run logs' 110 and 370 CPU hours plus the reference (about 10%). Both exceed the 24 h runner limit. |
| local (16 cores) | trial about 7.5 h, selective about 25 h (the studies' own last local runs, 24,739 s and 83,323 s, plus the reference), run one after the other. |

Choice: **local**, queue items 80 (trial) and 81 (selective), trial first.

## What runs

The two registered studies `adaptive-tmle-trial` and `adaptive-tmle-selective`, declared runs at
their declared budgets, through `tests/canonical/atmle_equivalence.py`. It runs the study's own
`regenerate.py` and, inside every replicate, also computes every `select_working_model` and
`WorkingDictionary.fit` call with the dense `bcf54f01` code and records the comparison. The hook
returns the candidate's results, so the study's values are the candidate's.

- Repository: cleverly-tmle, **frozen run branch `claude/x141-c1-run-3`** at commit `874e935c`. The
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
- Scratch: `C:\Users\erics\Documents\x141-c1\` (records `$R`, outputs `$O`, logs, summaries,
  the two plans worktrees: about 500 MB), the code worktree, and the driver's run scratch
  `%LOCALAPPDATA%\cleverly\runs\adaptive-tmle-trial\<key12>` and
  `%LOCALAPPDATA%\cleverly\runs\adaptive-tmle-selective\<key12>`. They are kept until the code
  PR merges (last section).

## Sequence

Windows PowerShell. Every step needs Eric's hands or a local session he has approved, since the
local auto mode refuses PowerShell steps. Logs and summaries are written outside `$O` (a declared
run refuses a non-empty `--output`). In Windows PowerShell 5.1, `*>` writes the log as UTF-16
and puts a `NativeCommandError` banner before the first stderr line; both are harmless.

**1a. Once.**

```powershell
cd C:\Users\erics\Documents\Projects\cleverly-tmle
git fetch origin claude/x141-c1-run-3
git worktree add C:\Users\erics\Documents\Projects\cleverly-tmle-x141-c1 -b claude/x141-c1-run-3 --track origin/claude/x141-c1-run-3
New-Item -ItemType Directory C:\Users\erics\Documents\x141-c1 | Out-Null
cd C:\Users\erics\Documents\Projects\cleverly-beta-plans
git fetch origin claude/project-thread-dy0om6 main
git worktree add C:\Users\erics\Documents\x141-c1\plans-row -b x141-c1-row --track origin/claude/project-thread-dy0om6
git worktree add C:\Users\erics\Documents\x141-c1\plans-records -b claude/x141-c1-records origin/main
```

The two plans worktrees are this run's own, so the local queue thread's plans checkout is never
switched. Also run the `.keep-scratch` block of the Cleanup section now.

**1b. In every new shell, and before every launch.**

```powershell
cd C:\Users\erics\Documents\Projects\cleverly-tmle-x141-c1
git rev-parse HEAD   # must print 874e935c
$PY = "C:\Users\erics\Documents\Projects\cleverly-tmle-beta-x90\.venv\Scripts\python.exe"
$D = "C:\Users\erics\Documents\x141-c1"
$env:PYTHONPATH = "C:\Users\erics\Documents\Projects\cleverly-tmle-x141-c1\src"
$env:OMP_NUM_THREADS=1; $env:OPENBLAS_NUM_THREADS=1; $env:MKL_NUM_THREADS=1; $env:VECLIB_MAXIMUM_THREADS=1; $env:NUMEXPR_NUM_THREADS=1
& $PY -c "import cleverly; print(cleverly.__file__)"   # must be under the worktree's src
& $PY -c "from tests.diagnostics.rm18_shared import _installed_digest; print(_installed_digest())"
$env:NUMBER_OF_PROCESSORS   # 16 expected, for --jobs 16; report another count
```

In a new shell, also set the current study's `$R` and `$O` line from step 2 or 5.

The printed pair's digest should start `a7b2289e`, the committed runs' stack. If it differs, continue (C1's
verdict does not depend on it) but report it, because the row thread's end-to-end diff then
compares two stacks.

**1c. Pre-flight (about 5 minutes, once).** A two-replicate smoke takes no declared-run guard:

```powershell
& $PY -m tests.canonical.atmle_equivalence run trial --record $D\pre --replicates 2 --output $D\pre-out --jobs 16 --fresh *> "$D\pre.stdout.log"
& $PY -m tests.canonical.atmle_equivalence summarize trial $D\pre --expected 34 --output "$D\pre-summary.json"
```

The smoke ends with a "cells whose coverage is below 50%" error at two replicates; that is
expected. The summary must show `"complete": true` and `"match": true`. If not, stop and report.
Then delete `$D\pre`, `$D\pre-out` and the smoke's run scratch (the `run scratch:` folder named
in `$D\pre.stdout.log`), and check `git status --porcelain` prints nothing.

**2. Trial, first launch (with `--fresh`, this once only).**

```powershell
$R = "$D\trial-records"; $O = "$D\trial-out"
& $PY -m tests.canonical.atmle_equivalence run trial --record $R --output $O --jobs 16 --fresh *> "$D\trial.stdout.log"
$LASTEXITCODE
```

Expected end: exit code 0 and `copied N files`. On a first launch the stdout log shows neither
`reusing N checkpointed replicates` nor `reusing the cached Python phase`. On any other end,
still do steps 3 and 4 and report; do not rerun.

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
$LASTEXITCODE
```

**Expected end: exit code 1**, after `copied N files`, with a `control verdicts` or `s6_cv`
performance failure. The committed run ended the same way: `s6_cv` fails its bias leg and is
accepted by exception. Do not rerun. Any other error is a failure to report, after step 6.

**6. Selective summary**, as in 3, with `selective`, `$D\selective-summary.json`; complete
needs `"replicates": 4800`. Then push (next section) and clean the tree as in 4 with
`adaptive_tmle_selective`.

## Checkpoints, progress and restarts

- The replication driver checkpoints every finished replicate in its run scratch on the laptop.
  The guide's checkpoint push to `<run branch>-ckpt` is waived: the run is local, its checkpoints
  stay on the laptop, and only this machine can resume it.
- Rate check, every 30 minutes, one line, through Python, which opens files without locking
  them (a .NET reader such as `[IO.File]::ReadLines` would lock a file a worker is appending to):
  `& $PY -c "import glob,sys; print(sum(1 for f in glob.glob(sys.argv[1]+'/*.jsonl') for l in open(f,encoding='utf-8',errors='replace') if l.strip()))" $R`
  replicates so far. Trial expects about 105 a minute (47,600 in about 7.5 h); selective about 3
  a minute (4,800 in about 25 h). Tell the X141 thread when the rate is more than 50% slower.
- At each rate check, also check that no record went to a fallback file (the hook writes one
  only when a record file stays locked): `Get-ChildItem $R -Filter '*-*.jsonl'` must list
  nothing; report any file at once (its records still count).
- Every 3 hours, push a partial summary (the literal lines at the end of the next section), so a
  successor sees progress.
- **Relaunch after a stop**, step 1b only; no fetch, no reset, no `--fresh`:
  1. `git rev-parse HEAD` must still print `874e935c`.
  2. Move any untracked files the run wrote under `tests/canonical/` out of the tree, run
     `git checkout -- tests/canonical/`, and check `git status --porcelain` prints nothing.
  3. Empty `$O` (keep `$R`).
  4. Run the first launch's command **without `--fresh`**, with the same `$R`. The stdout log must
     show `cleverly-adaptive-tmle/<label>: reusing N checkpointed replicates` (selective:
     `cleverly-adaptive-tmle-selective/...`) with N close to the last rate-check count, or
     `reusing the cached Python phase` if the fits had all finished. `summarize` keeps each
     replicate's latest line.

## Where results go

The two plans worktrees of step 1a. `<study>` is `trial` or `selective`.

**Row branch** (the row's open plans PR), worktree `$D\plans-row`, under `rows/X141/c1/<study>/`:
the summary, **all of `$O`** (about 3 MB: the study's artifacts, `run.log`, `manifest.json`, and
`failures.csv` if any) and the stdout log's tail.

```powershell
$P = "$D\plans-row\rows\X141\c1\<study>"
New-Item -ItemType Directory -Force $P | Out-Null
Copy-Item "$D\<study>-summary.json" "$P\summary.json"
if (Test-Path "$P\out") { Remove-Item -Recurse -Force "$P\out" }   # a retried push copies afresh
Copy-Item -Recurse "$O" "$P\out"
Get-Content "$D\<study>.stdout.log" -Tail 200 | Set-Content -Encoding UTF8 "$P\stdout-tail.txt"
Push-Location $D\plans-row
git add rows/X141/c1
git commit -m "X141 C1 <study> results"
git pull --rebase origin claude/project-thread-dy0om6
git push origin HEAD:claude/project-thread-dy0om6
Pop-Location   # back in the code worktree
```

**Results branch `claude/x141-c1-records`** (never merged; it keeps the records, about 60 MB
gzipped, out of the plans history), worktree `$D\plans-records`, under `x141-c1/<study>/`: the
gzipped records and the mismatch inputs, if any.

```powershell
$P = "$D\plans-records\x141-c1\<study>"
New-Item -ItemType Directory -Force $P | Out-Null
& $PY -c "import gzip,shutil,sys,os; [shutil.copyfileobj(open(f,'rb'), gzip.open(os.path.join(sys.argv[1], os.path.basename(f)+'.gz'),'wb')) for f in sys.argv[2:]]" $P (Get-ChildItem $R\*.jsonl).FullName
if (Test-Path $R\mismatch) { Copy-Item -Recurse $R\mismatch "$P\mismatch" }
Push-Location $D\plans-records
git add x141-c1
git commit -m "X141 C1 <study> records"
git push -u origin claude/x141-c1-records
Pop-Location   # back in the code worktree
```

The partial summaries of the progress section go to the row branch with these lines only (never
the `$O` copy above, which waits for the end of the study):

```powershell
& $PY -m tests.canonical.atmle_equivalence summarize <study> $R --output "$D\<study>-summary-partial.json"
$P = "$D\plans-row\rows\X141\c1\<study>"
New-Item -ItemType Directory -Force $P | Out-Null
Copy-Item "$D\<study>-summary-partial.json" "$P\summary-partial.json"
Push-Location $D\plans-row
git add rows/X141/c1
git commit -m "X141 C1 <study> partial summary"
git pull --rebase origin claude/project-thread-dy0om6
git push origin HEAD:claude/project-thread-dy0om6
Pop-Location
```
When `git push` fails server-side ("commit_refs"),
push the files through the REST git data API ([environment](../../guide/environment.md)).

Do not commit or change anything in the code worktree. Report to the X141 thread with
`$LASTEXITCODE`, whether `$O` holds `failures.csv`, and the summary's `complete`, `replicates`,
`replicates_failed`, `replicates_mismatched`, `broken_lines`, `largest_coef_relative`,
`largest_value_relative`, `solver_paths` and the wall time.

## Cleanup

At step 1a, put a `.keep-scratch` file in each study's top-level run folder, where the weekly
scratch sweep looks for it, so the run scratch is kept until the code PR merges:

```powershell
foreach ($study in "adaptive-tmle-trial", "adaptive-tmle-selective") {
  $F = "$env:LOCALAPPDATA\cleverly\runs\$study"
  New-Item -ItemType Directory -Force $F | Out-Null
  Set-Content -Encoding UTF8 "$F\.keep-scratch" "X141 C1: kept until the X141 code PR merges"
}
```

Keep `$D` and both run scratch folders until the X141 code PR merges (the row thread may
regenerate a study from them, and the guide keeps a declared run's scratch until its results
PR merges); the row thread then asks for the cleanup: remove the worktree
(`git worktree remove C:\Users\erics\Documents\Projects\cleverly-tmle-x141-c1`, and the two
plans worktrees from the plans checkout with `git worktree remove`), delete the local branches
`claude/x141-c1-run-3`, `x141-c1-row` and `claude/x141-c1-records` (`git branch -D`), delete the
two `.keep-scratch` files in `%LOCALAPPDATA%\cleverly\runs\adaptive-tmle-*\`, delete
`C:\Users\erics\Documents\x141-c1\` and both
`%LOCALAPPDATA%\cleverly\runs\adaptive-tmle-*\<key12>` folders named in the run logs, and delete
the branch `claude/x141-c1-records` once its records are no longer needed.
