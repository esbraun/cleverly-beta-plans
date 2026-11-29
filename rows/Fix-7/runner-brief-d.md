# Runner brief: Fix-7 part D (four refuter studies, declared runs)

PRIORITY: fix study. This is a run-only task. Do not change code, thresholds, seeds, tests or
artifacts in cleverly-tmle beyond committing what the runs write, do not change the plan, and do not
rerun anything to change a result. Do not read the results against the plan: report the numbers,
and the owner thread ("Fix Fix-7 study-design faults") reads them.

## Placement

Cloud, one runner, the four studies in sequence. The last full runs took 682 s, 6,123 s
(resumed), 393 s on 16 cores and 3,220 s on 4 cores. This run adds 800 primary draws per scenario
(4,800 fits at about 0.1 s) and leaves every property phase as it was, so expect about 3.5 hours
of wall clock on 4 cores plus about an hour to set up and push. No R runs.

## Setup

Use a fresh clone of cleverly-tmle with its own `.venv` (`uv sync --extra dev`). Never symlink a
`.venv` from another checkout: an untracked symlink makes the tree unclean, and the driver refuses
to start.

Branch `claude/fix7-d`, commit `8090f1b`. Check out the branch, confirm
`git rev-parse --short=7 HEAD` prints `8090f1b`, `git status -s` is empty, and HEAD equals
`origin/claude/fix7-d`. Nobody else pushes to this branch during the run.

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

## The four runs

Run them one at a time, in this order, and commit and push each before the next starts (the
driver refuses a dirty tree or a HEAD ahead of its upstream):

| # | study | directory under `tests/canonical/` |
| --- | --- | --- |
| 1 | `refuter-calibration-point` | `refuter_calibration_point` |
| 2 | `refuter-calibration-band` | `refuter_calibration_band` |
| 3 | `refuter-sampled` | `refuter_sampled` |
| 4 | `refuter-calibration-longitudinal` | `refuter_calibration_longitudinal` |

For each, with `S` the directory name and `k` the run number of that study (1 at first):

```bash
O=$HOME/fix7-d-$S-run-$k; test ! -e $O
nohup python tests/canonical/$S/regenerate.py --output $O --jobs $L > $HOME/fix7-d-$S-run-$k.log 2>&1 &
```

Pass no `--replicates` (that makes it a smoke run) and no other flag. The driver checks the tree,
the upstream and the thread variables, and refuses to start otherwise: report a refusal. It prints
its scratch and checkpoint paths near the top of the log: record them. It writes into `$O` and
copies the artifacts into `tests/canonical/$S/` at the end.

Relaunch after a stop: the run key hashes the tree, so first move any untracked or modified file
under `tests/canonical/$S/` out of the tree (for example to `$HOME/fix7-d-moved/`), restore
modified tracked files with `git checkout -- tests/canonical/$S/`, check `git status -s` is empty,
then run the same command with a new empty output (`k` + 1) and no `--fresh`. Confirm the log says
it reused the cached phases.

A failing verdict that still published the run (the driver copies, then exits with its error) is a
result, not a crash. Do not rerun it.

When a run finishes:

```bash
git status -s   # only files under tests/canonical/$S/
git add tests/canonical/$S/
git commit -m "Fix-7 D: run $S with the sanity phase at 1,000" \
  -m "<exit status, error line if any>" \
  -m "Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>"
git push -u origin claude/fix7-d
```

## Push fallback

If `git push` fails server-side ("commit_refs"), push the same files with the GitHub `push_files`
tool to the same branch, then `git fetch origin claude/fix7-d && git reset --hard
origin/claude/fix7-d` so HEAD equals the upstream before the next run. Do not open a pull request:
the owner thread opens the part's PR.

## Report

In your final message, for each study: the run commit; `nproc --all`; wall and CPU time; any
restarts and what was reused; the scratch and checkpoint paths; the driver's exit status and error
line; and the rows of `performance-tests.csv` with `se_ratio`, `se_ratio_ci_lower`,
`se_ratio_ci_upper`, `coverage` and `passed`, as printed. Stop and report if the four together pass
24 CPU-h.
