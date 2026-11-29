# Runner brief: X81 PR 2, `adaptive-iptw-regime-missing-crossfit` declared run

This is a run-only task. Do not change code, thresholds, seeds, tests or artifacts in
cleverly-tmle, do not change the plan, and do not rerun anything to change a result. Do not read
the results against the plan: report the numbers and the X81 thread reads them.

## Placement

Cloud. The work is about 0.53 CPU-h measured (declared budget 0.8 CPU-h): the primary at 1,000
replications and two scenes at 800 each, no comparator, no R phase. On 4 cores that is about 10 to
15 minutes of wall clock plus about an hour to set up and push. The local Study queue holds
hundreds of CPU-h ahead of it, so a local run would wait days.

## Setup

- Repository: cleverly-tmle, branch `claude/x81-pr2`, commit `a65c5fac2` (the declaration).
  Check out that branch, confirm `git rev-parse --short=9 HEAD` prints `a65c5fac2` and
  `git status -s` is empty. Nobody else pushes to this branch during the run.
- Build the venv if it is missing: `uv sync --extra dev`.
- In every shell:

```bash
cd <cleverly-tmle checkout>
source .venv/bin/activate
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
L=$(nproc --all)
```

- Check the design before the run, and stop and report if anything fails:

```bash
python -m pytest -q tests/unit/test_adaptive_iptw_regime_missing_crossfit_design.py 2>&1 | tail -5   # 22 passed
```

## Keepalive

Cloud runner machines restart when a session sits idle, which kills background jobs. Keep the
session active for the whole run with foreground sleep-and-check polling every 3 to 5 minutes (a
single `sleep 180; <check>` command per call), never end your turn mid-run, and resume from
checkpoints after a restart. Each check prints one short line: process alive, the last log line,
the count of files under `$O`. Never print a log tail.

## The run

```bash
O=$HOME/x81-pr2-run-1; test ! -e $O
nohup python tests/canonical/adaptive_iptw_regime_missing_crossfit/regenerate.py --output $O --jobs $L \
  > $HOME/x81-pr2-run-1.log 2>&1 &
```

Pass no other flag (`--replicates` makes it a smoke run). The driver refuses to start unless the
tree is clean, HEAD equals its upstream and every thread variable is 1; if it refuses, report the
refusal. It prints its scratch and checkpoint paths near the top of the log: record them.

Relaunch after a stop: the driver writes primary artifacts into
`tests/canonical/adaptive_iptw_regime_missing_crossfit/` before its property phase ends, and its
run key hashes the tree. Before relaunching, move those untracked files out of the tree (for
example into `$HOME/x81-moved/`), check `git status -s` is empty, then run the same command with a
new empty output (`$HOME/x81-pr2-run-2`, and so on) and no `--fresh`. Confirm the log says it
reused the cached phases.

A gated verdict that fails still publishes the run: the driver copies its artifacts into the study
directory and then exits with its error. That is a result, not a crash. Do not rerun it.

Stop and report where it stands if the run passes 1.5 CPU-h.

## When it finishes

1. `git status -s` lists the new artifacts under
   `tests/canonical/adaptive_iptw_regime_missing_crossfit/` and nothing else. Commit them all on
   the branch, with the driver's exit status and error line, if any, in the commit body:

```bash
git add tests/canonical/adaptive_iptw_regime_missing_crossfit/
git commit -m "Run adaptive-iptw-regime-missing-crossfit at the declared size" \
  -m "<exit status, error line if any>" \
  -m "Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>"
git push -u origin claude/x81-pr2
```

   If `git push` fails server-side ("commit_refs"), push the same files with the GitHub
   `push_files` tool to the same branch. Do not open a pull request: the X81 thread opens it.
2. Report to the X81 thread, in your final message: the run commit; `nproc --all`; wall and CPU
   time; any restarts and what was reused; the scratch and checkpoint paths; the driver's exit
   status and error line; and the rows of `properties.csv` and the primary's truth rows with
   their verdicts, as printed.
