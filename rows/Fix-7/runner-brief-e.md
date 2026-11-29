# Runner brief: Fix-7 part E (`adaptive-iptw`, declared run)

PRIORITY: fix study. This is a run-only task. Do not change code, thresholds, seeds, tests or
artifacts in cleverly-tmle beyond committing what the run writes, do not change the plan, and do
not rerun anything to change a result. Do not read the results against the plan: report the
numbers, and the owner thread ("Fix Fix-7 study-design faults") reads them.

## Placement

Cloud, one runner. The smoke on 2026-11-29 (2 fits per scene, one cloud core, threads at 1)
gives about 15 CPU-h for the property phase at the new sizes (`R_BIAS` 1,200, `R_LADDER` 1,400,
`R_CAL` 4,400); scaled from the last full run, about 10. On 4 cores expect 3 to 4 hours of wall
clock plus about an hour to set up and push. No R runs. The local laptop is held by long R
items.

## Setup

Use a fresh clone of cleverly-tmle with its own `.venv` (`uv sync --extra dev`). Never symlink a
`.venv` from another checkout: an untracked symlink makes the tree unclean, and the driver refuses
to start.

Branch `claude/fix7-e`, commit `e4138ae`. Check out the branch, confirm
`git rev-parse --short=7 HEAD` prints `e4138ae`, `git status -s` is empty, and HEAD equals
`origin/claude/fix7-e`. Nobody else pushes to this branch during the run.

```bash
cd <cleverly-tmle checkout>
source .venv/bin/activate
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
L=$(nproc --all)
O=$HOME/fix7-e-run-1; test -e $O && { echo "output exists"; exit 1; }
nohup python tests/canonical/adaptive_iptw/regenerate.py --output $O --jobs $L > $HOME/fix7-e-run-1.log 2>&1 &
```

Pass no `--replicates` (that makes it a smoke run) and no other flag. The driver checks the tree,
the upstream and the thread variables, and refuses to start otherwise: report a refusal. It prints
its scratch and checkpoint paths near the top of the log (checkpoints under
`~/.cache/cleverly/runs/adaptive-iptw/<key>`): record them. It writes into `$O` and copies the
artifacts into `tests/canonical/adaptive_iptw/` at the end.

## Keepalive

Cloud runner machines restart when a session sits idle, which kills background jobs. Keep the
session active for the whole run with foreground sleep-and-check polling every 3 to 5 minutes
(a single `sleep 240; <check>` command per call), never end your turn mid-run, and resume from
checkpoints after a restart. Each check prints one short line: process alive, the count of files
in the checkpoint directory, and the last log line. Never print a log tail.

Relaunch after a stop: the run key hashes the tree, so first move any untracked or modified file
under `tests/canonical/adaptive_iptw/` out of the tree (for example to `$HOME/fix7-e-moved/`),
restore modified tracked files with `git checkout -- tests/canonical/adaptive_iptw/`, check
`git status -s` is empty, then run the same command with a new empty output (`run-2`, and so on)
and no `--fresh`. Confirm the log says it reused the checkpoints.

A failing verdict that still published the run (the driver copies, then exits with its error) is a
result, not a crash. Do not rerun it.

## When it finishes

```bash
git status -s   # only files under tests/canonical/adaptive_iptw/
git add tests/canonical/adaptive_iptw/
git commit -m "Fix-7 E: run adaptive-iptw at the family-wise sizes" \
  -m "<exit status, error line if any>" \
  -m "Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>"
git push -u origin claude/fix7-e
```

If `git push` fails server-side ("commit_refs"), push the same files with the GitHub `push_files`
tool to the same branch. Do not open a pull request: the owner thread opens the part's PR.

## Report

In your final message: the run commit; `nproc --all`; wall and CPU time; any restarts and what
was reused; the scratch and checkpoint paths; the driver's exit status and error line; the
`passed` column of `performance-tests.csv`; and every row of `properties.csv` whose verdict is not
a pass, as printed. Stop and report if the run passes 25 CPU-h.
