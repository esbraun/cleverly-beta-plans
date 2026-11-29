# Runner brief: Fix-7 part C (`weighted-ltmle-crossfit`, complete run with R)

PRIORITY: fix study. This is a run-only task. Do not change code, thresholds, seeds, tests or
artifacts in cleverly-tmle beyond committing what the run writes, do not change the plan, and do
not rerun anything to change a result. Do not read the results against the plan: report the
numbers, and the owner thread ("Fix Fix-7 study-design faults") reads them.

## Placement

Local (the `lmtp` R reference cannot download its packages in the cloud). Local Study queue item
67, to run ahead of items 64 to 66 (pending R comparator items) because it moves Python verdicts of
a fix row. BD-P2's 19,892 paired draws took 16,350 s on 16 cores, so the 800 R replicates are well
under an hour, plus the Python primary and property phases (the last full run's cost): under 2
hours in all on the laptop once it starts.

## Setup

Use a checkout of cleverly-tmle with its own `.venv` (WSL, as for the other R items). Never
symlink a `.venv` from another checkout.

Branch `claude/fix7-c`, commit `ae1c857`. Check out the branch, confirm
`git rev-parse --short=7 HEAD` prints `ae1c857`, `git status -s` is empty, and HEAD equals
`origin/claude/fix7-c`. Nobody else pushes to this branch during the run.

```bash
cd <cleverly-tmle checkout>
source .venv/bin/activate
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
L=$(nproc --all)
O=$HOME/fix7-c-run-1; test -e $O && { echo "output exists"; exit 1; }; mkdir -p $O
nohup python -m tests.canonical.weighted_lmtp_ltmle.regenerate --output $O --jobs $L \
  > $HOME/fix7-c-run-1.log 2>&1 &
```

Pass no `--replicates`, no `--skip-reference` and no other flag: this is a complete rerun, R
reference included (the runner's `row_for` now writes the Hájek SE, so the committed reference rows
are stale). The driver builds or reuses the `cleverly-lmtp-crossfit:1.5.4` image and runs its
container with `--rm`.

Poll with one short status line: process alive, the last log line, the R checkpoint count if the
log names one.

Relaunch after a stop: check `git status -s` is empty (move any untracked file the driver wrote
inside the tree to `$HOME/fix7-c-moved/`), then run the same command with a new empty output
(`$HOME/fix7-c-run-2`, and so on). Confirm the log says it reused cached phases and R checkpoints.

A failing verdict that still wrote `manifest.json` is a result, not a crash. Do not rerun it.

## When it finishes

Copy every file in `$O` whose name already exists in `tests/canonical/weighted_lmtp_ltmle/`,
plus `reference-inference.csv.gz` and any failure files (`*failures*`, `*accounting*`,
`*witnesses*`) it wrote. List any other file name in your report without copying it. Then:

```bash
git status -s   # only files under tests/canonical/weighted_lmtp_ltmle/
git add tests/canonical/weighted_lmtp_ltmle/
git commit -m "Fix-7 C: run weighted-ltmle-crossfit with lmtp primary rows on the Hajek SE" \
  -m "<exit status, error line if any>" \
  -m "Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>"
git push -u origin claude/fix7-c
```

If `git push` fails server-side ("commit_refs"), push the same files with the GitHub `push_files`
tool. Do not open a pull request. Afterwards run the Docker hygiene step of guide/studies.md.

## Report

The run commit; `nproc --all`; wall and CPU time for the R and Python phases; any restarts and
what was reused; the output path; the driver's exit status and error line; `summary.csv`'s
`passed` column, `equivalence.csv`, and the rows of `properties.csv` whose verdict is not a pass,
as printed. Stop and report if the run passes 6 hours of wall clock.
