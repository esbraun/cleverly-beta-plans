# Runner brief: X75 S1 `mtp-tuning-extensions` (declared run)

This is a run-only task. Do not change code, thresholds, seeds, tests or artifacts in
cleverly-tmle beyond committing what the run writes, do not change the plan, and do not rerun
anything to change a result. Do not read the results against the plan: report the numbers, and
the X75 owner thread reads them.

## Placement

Cloud, one runner (the driver has no `--shard`). Work: about 27 CPU-h. The pilot measured 1.8 to
6.4 CPU-s per fit across the seven calibration cells (25.6 CPU-s for one fit of each), so 3,600
replicates of each is about 25.6 CPU-h, plus about 1 CPU-h of primaries. On 4 cores that is
about 7 hours of wall clock, plus about an hour to set up and push. The laptop holds queue item
63 until about 2026-12-01. No R runs.

## Setup

Use a fresh clone of cleverly-tmle with its own `.venv` (`uv sync --extra dev`). Never symlink a
`.venv` from another checkout: an untracked symlink makes the tree unclean, and the driver refuses
to start.

Create the run branch from the declaration commit and push it:

```bash
git fetch origin claude/project-thread-8g37jr
git checkout -b claude/x75-s1-run 7f21017
git push -u origin claude/x75-s1-run
```

Confirm `git rev-parse --short=7 HEAD` prints `7f21017`, `git status -s` is empty, and HEAD equals
`origin/claude/x75-s1-run`. Nobody else pushes to this branch during the run.

```bash
cd <cleverly-tmle checkout>
source .venv/bin/activate
export PYTHONPATH=$PWD
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
L=$(nproc --all)
```

## Keepalive

Cloud runner machines restart when a session sits idle, which kills background jobs. Keep the
session active for the whole run with foreground sleep-and-check polling every 3 to 5 minutes
(a single `sleep 240; <check>` command per call), never end your turn mid-run, and resume from
checkpoints after a restart. Each check prints one short line: process alive, the last log line,
and the count of files under the output directory. Never print a log tail.

## The run

With `k` the run number (1 at first):

```bash
O=$HOME/x75-s1-run-$k; test ! -e $O
nohup python tests/canonical/mtp_tuning_extensions/regenerate.py --output $O --jobs $L > $HOME/x75-s1-run-$k.log 2>&1 &
```

Pass no `--replicates` (that makes it a smoke run) and no other flag. The driver checks the tree,
the upstream and the thread variables, and refuses to start otherwise: report a refusal. It prints
its scratch and checkpoint paths near the top of the log: record them. It writes into `$O` and
copies the artifacts into `tests/canonical/mtp_tuning_extensions/` at the end.

Check at the first checkpoint: if the measured rate puts the finish more than 50% past the
estimate above (about 10.5 hours of run time on 4 cores), tell the owner thread through your report
line and keep running.

Relaunch after a stop: the run key hashes the tree, so first move any untracked or modified file
under `tests/canonical/mtp_tuning_extensions/` out of the tree (for example to `$HOME/x75-s1-moved/`),
restore modified tracked files with `git checkout -- tests/canonical/mtp_tuning_extensions/`, check
`git status -s` is empty, then run the same command with a new empty output (`k` + 1) and no
`--fresh`. Confirm the log says it reused the cached phases.

A failing verdict that still published the run (the driver copies, then exits with its error) is a
result, not a crash. Do not rerun it.

When the run finishes:

```bash
git status -s   # only files under tests/canonical/mtp_tuning_extensions/
git add tests/canonical/mtp_tuning_extensions/
git commit -m "X75 S1: declared run of mtp-tuning-extensions" \
  -m "<exit status, error line if any>" \
  -m "Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>"
git push -u origin claude/x75-s1-run
```

## Push fallback

If `git push` fails server-side ("commit_refs"), push the same files with the GitHub `push_files`
tool to the same branch. Do not open a pull request: the owner thread registers the result in
the row's PR.

## Report

In your final message: the run commit; `nproc --all`; wall and CPU time; any restarts and what
was reused; the scratch and checkpoint paths; the driver's exit status and error line; and the
rows of `performance-tests.csv` with `se_ratio`, `se_ratio_ci_lower`, `se_ratio_ci_upper`,
`coverage` and `passed`, as printed. Stop and report if the run passes 40 CPU-h.
