# Runner brief: X75 S2 `point-mtp-tuning` (declared run)

This is a run-only task. Do not change code, thresholds, seeds, tests or artifacts in
cleverly-tmle beyond committing what the run writes, do not change the plan, and do not rerun
anything to change a result. Do not read the results against the plan: report the numbers, and
the X75 owner thread reads them.

## Placement

Cloud, one runner. Work: about 12.2 CPU-h (`point_mtp_tuning_properties.BUDGET`: 4,000
calibration replicates on each of 10 rows across 6 fit sets, the strata set at n = 6,000, plus
1,000 primaries per cell). On 4 cores that is about 3 to 3.5 hours of wall clock, plus about an
hour to set up and push. Local is not an option: the laptop holds queue item 63 until about
2026-12-01. No R runs.

## Setup

Use a fresh clone of cleverly-tmle with its own `.venv` (`uv sync --extra dev`). Never symlink a
`.venv` from another checkout: an untracked symlink makes the tree unclean, and the driver refuses
to start.

Run 1 (at `d85344c`) fitted every replicate, then the manifest writer refused the
configuration key `n`, which the record owns; nothing was published. `5d2b0b2` renames that key
and changes nothing a fit reads. The run key hashes HEAD, so this run refits from the start.

Move the run branch to the fixed commit (a fast-forward of `d85344c`) and push it, or create it
there if it does not exist:

```bash
git fetch origin claude/project-thread-8g37jr
git checkout -B claude/x75-s2-run 5d2b0b2
git push -u origin claude/x75-s2-run
```

Confirm `git rev-parse --short=7 HEAD` prints `5d2b0b2`, `git status -s` is empty, and HEAD equals
`origin/claude/x75-s2-run`. Nobody else pushes to this branch during the run.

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
O=$HOME/x75-s2-run-$k; test ! -e $O
nohup python tests/canonical/point_mtp_tuning/regenerate.py --output $O --jobs $L > $HOME/x75-s2-run-$k.log 2>&1 &
```

Pass no `--replicates` (that makes it a smoke run) and no other flag. The driver checks the tree,
the upstream and the thread variables, and refuses to start otherwise: report a refusal. It prints
its scratch and checkpoint paths near the top of the log: record them. It writes into `$O` and
copies the artifacts into `tests/canonical/point_mtp_tuning/` at the end.

Check at the first checkpoint: if the measured rate puts the finish more than 50% past the
estimate above (about 5 hours of run time on 4 cores), tell the owner thread through your report
line and keep running.

Relaunch after a stop: the run key hashes the tree, so first move any untracked or modified file
under `tests/canonical/point_mtp_tuning/` out of the tree (for example to `$HOME/x75-s2-moved/`),
restore modified tracked files with `git checkout -- tests/canonical/point_mtp_tuning/`, check
`git status -s` is empty, then run the same command with a new empty output (`k` + 1) and no
`--fresh`. Confirm the log says it reused the cached phases.

A failing verdict that still published the run (the driver copies, then exits with its error) is a
result, not a crash. Do not rerun it.

When the run finishes:

```bash
git status -s   # only files under tests/canonical/point_mtp_tuning/
git add tests/canonical/point_mtp_tuning/
git commit -m "X75 S2: declared run of point-mtp-tuning" \
  -m "<exit status, error line if any>" \
  -m "Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>"
git push -u origin claude/x75-s2-run
```

## Push fallback

If `git push` fails server-side ("commit_refs"), push the same files with the GitHub `push_files`
tool to the same branch. Do not open a pull request: the owner thread registers the result in
the row's PR.

## Report

In your final message: the run commit; `nproc --all`; wall and CPU time; any restarts and what
was reused; the scratch and checkpoint paths; the driver's exit status and error line; and the
rows of `performance-tests.csv` with `se_ratio`, `se_ratio_ci_lower`, `se_ratio_ci_upper`,
`coverage` and `passed`, as printed. Stop and report if the run passes 20 CPU-h.
