# X97 runner brief: `conditional-projection` full declared run (local queue item 56)

Run-only brief for the local Study queue thread. Follow it exactly. Make no design judgment: do not
change code, thresholds, seeds, tests or artifacts, and do not rerun to change a result. Report back
to the thread "Add paired risk comparison of CATE scores" (the X97 row thread), which reads and
registers the result.

Not a fix study (no PRIORITY header): run it after the queued fix studies. Budget: 50.75 CPU-h by
the module's cost model, about 3.2 h wall on 16 cores (`weighted_sl_2k` is 43.8 CPU-h of it);
60 CPU-h is the ceiling. Reading: `rows/X97/plan.md` section 5.2 and
`rows/X97/design-review-conditional-projection.md`.

## 1. Setup (PowerShell, in the cleverly-tmle clone)

```
git fetch origin claude/x97-conditional-projection-run
git checkout -B claude/x97-conditional-projection-run origin/claude/x97-conditional-projection-run
git branch --set-upstream-to=origin/claude/x97-conditional-projection-run
git rev-parse HEAD      # must print c449be6fafafea063e54d0ed380c2121f3c66683
git status -s           # must print nothing (the clone uses autocrlf)
uv pip install -e ".[dev,docs]"
.\.venv\Scripts\python.exe -c "import cleverly; print(cleverly.__file__)"   # must point into this clone
```

The run guard refuses unless HEAD equals the pushed upstream of the same branch name and the tree
is clean. If a check fails, stop and report.

## 2. Run

Use a new empty output directory outside the repo. Do not pass `--replicates` or `--fresh`.

```
$env:OMP_NUM_THREADS="1"; $env:OPENBLAS_NUM_THREADS="1"; $env:MKL_NUM_THREADS="1"; $env:VECLIB_MAXIMUM_THREADS="1"; $env:NUMEXPR_NUM_THREADS="1"
.\.venv\Scripts\python.exe -m tests.canonical.conditional_projection.regenerate --output C:\Users\erics\cp-x97-run-1 --jobs 16
```

Record the "run scratch: ..." line (under `%LOCALAPPDATA%\cleverly\runs\conditional-projection\<key>\`).

## 3. Relaunch after a stop

1. Move every untracked or modified file under `tests/canonical/conditional_projection/` out of
   the repo, then confirm `git status -s` prints nothing.
2. Relaunch the same command with a NEW empty output dir (`cp-x97-run-2`, ...). Never `--fresh`.
3. Confirm `run.log` says "resumed from <scratch>" and the log reports reused checkpointed
   replicates. If the scratch is refused as written under a different key, stop and report.

## 4. Read the outcome

- **Pass:** exit 0, with "wrote N artefacts and a manifest to ..." and "copied N files ...".
- **Fail:** non-zero exit with `RuntimeError: <name> gates failed:` and a table per gate. The
  artifacts are still copied. Do not interpret the reds; report them.

Either way, list the red cells: rows of `properties.csv` with `passed` or `property_passed` False,
and rows of `performance-tests.csv` with `passed` False.

## 5. Commit and push

The run writes `replicates.parquet`, `summary.csv`, `equivalence.csv`, `performance-tests.csv`,
`property-replicates.parquet`, `properties.csv`, `manifest.json` and `run.log` into
`tests/canonical/conditional_projection/`. If `property-failures.csv`,
`property-failure-accounting.csv` or `property-failure-witnesses.parquet` is in the output dir,
copy it in by hand.

```
git add tests/canonical/conditional_projection/
git commit -m "Register the conditional-projection declared run (X97)"
git push -u origin claude/x97-conditional-projection-run
```

Commit only files in that directory; never hand-edit `manifest.json`. Do not open a PR. Keep the
run cache and output dirs.

## 6. Report

Message the X97 row thread with: the result commit SHA, pass or fail, exit code, wall time, every
red cell (group, row, value, threshold), the run-scratch path, and any relaunch with its reuse lines.
