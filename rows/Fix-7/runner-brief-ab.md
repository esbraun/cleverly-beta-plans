# Runner brief: Fix-7 parts A and B (two plain regenerations)

PRIORITY: fix study. This is a run-only task. Do not change code, thresholds, seeds, tests or
artifacts in cleverly-tmle beyond committing what the runs write, do not change the plan, and do not
rerun anything to change a result. Do not read the results against the plan: report the numbers,
and the owner thread ("Fix Fix-7 study-design faults") reads them.

## Placement

Cloud, one runner, A then B. Part A's property phase is about 4 CPU-h (smoke at `305c37c` on one
cloud core: 0.26 s per power fit at n = 10,000). Part B's property phase is about 0.35 CPU-h
(smoke on 2026-11-29: 19,600 fits at 0.04 to 0.13 s). On 4 cores that is about 1.5 hours of wall
clock plus about an hour to set up and push: about 2.5 hours to two pushed results. No R runs:
both reuse their committed R reference rows with `--skip-reference`. The local laptop is held by
long R items, so a local run would wait days.

## Setup (both parts)

Use a fresh clone of cleverly-tmle with its own `.venv` (`uv sync --extra dev`). Never symlink a
`.venv` from another checkout: an untracked symlink makes the tree unclean.

```bash
cd <cleverly-tmle checkout>
source .venv/bin/activate
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
L=$(nproc --all)
```

## Keepalive

Cloud runner machines restart when a session sits idle, which kills background jobs. Keep the
session active for the whole run with foreground sleep-and-check polling every 3 to 5 minutes
(a single `sleep 240; <check>` command per call), never end your turn mid-run, and resume from
checkpoints after a restart. Each check prints one short line: process alive, the last log line,
and the count of files under the output directory. Never print a log tail.

## Part A: `stochastic-categorical-ltmle`

Branch `claude/fix7-a`, commit `d54dd2e`. Check out the branch, confirm
`git rev-parse --short=7 HEAD` prints `d54dd2e`, `git status -s` is empty, and HEAD equals
`origin/claude/fix7-a`. Nobody else pushes to this branch during the run.

```bash
O=$HOME/fix7-a-run-1; test ! -e $O && mkdir -p $O
nohup python -m tests.canonical.stochastic_categorical_ltmle.regenerate --skip-reference \
  --output $O --jobs $L > $HOME/fix7-a-run-1.log 2>&1 &
```

Pass no `--replicates` and no other flag. The output must be outside the repository, so the
manifest records a clean tree.

Relaunch after a stop: check `git status -s` is empty (move any untracked file the driver wrote
inside the tree to `$HOME/fix7-a-moved/`), then run the same command with a new empty output
(`$HOME/fix7-a-run-2`, and so on). Confirm the log says it reused cached phases.

A failing verdict that still wrote `manifest.json` is a result, not a crash. Do not rerun it.

When it finishes, copy every file in `$O` whose name already exists in
`tests/canonical/stochastic_categorical_ltmle/`, plus any property or comparator failure files
(`*failures*`, `*accounting*`, `*witnesses*`) it wrote. List any other file name in your report
without copying it. Then:

```bash
git status -s   # only modified or new files under tests/canonical/stochastic_categorical_ltmle/
git add tests/canonical/stochastic_categorical_ltmle/
git commit -m "Fix-7 A: run stochastic-categorical-ltmle with the power cell at n = 10,000" \
  -m "<exit status, error line if any>" \
  -m "Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>"
git push -u origin claude/fix7-a
```

## Part B: `weighted-ltmle`

Branch `claude/fix7-b`, commit `65f5cf4`. Same checks as part A (HEAD `65f5cf4`, clean,
equal to `origin/claude/fix7-b`).

```bash
O=$HOME/fix7-b-run-1; test ! -e $O && mkdir -p $O
nohup python -m tests.canonical.weighted_ltmle.regenerate --skip-reference \
  --output $O --jobs $L > $HOME/fix7-b-run-1.log 2>&1 &
```

Relaunch, copy and commit exactly as in part A, into `tests/canonical/weighted_ltmle/`, with the
commit title "Fix-7 B: run weighted-ltmle with the targeting family at R = 3,600", pushed to
`claude/fix7-b`.

## Push fallback

If `git push` fails server-side ("commit_refs"), push the same files with the GitHub `push_files`
tool to the same branch. Do not open a pull request: the owner thread opens each part's PR.

## Report

In your final message, for each part: the run commit; `nproc --all`; wall and CPU time; any
restarts and what was reused; the output path; the driver's exit status and error line; the
`passed` column of `summary.csv` and `performance-tests.csv`; and the rows of `properties.csv`
whose verdict is not a pass, as printed. Stop and report if part A passes 8 CPU-h or part B passes
2 CPU-h.
