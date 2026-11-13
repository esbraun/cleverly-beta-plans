# PRIORITY: fix study. Runner brief: `small-sample-wald` (Fix-3 PR 1)

Run exactly this brief. No design judgment: do not change code, thresholds, seeds, tests or
artifacts, and never rerun to change a result. Report back to the Fix-3 thread ("Fix small-strata
Wald intervals") through the coordinator when done or blocked.

## Machine and keepalive

Cloud runner machines restart when a session sits idle, which kills background jobs. Keep the
session active for the whole run: start the run in the background with its log redirected to a
file, then poll in the foreground (sleep a few minutes, check the log and the process), and never
end your turn mid-run. After any restart, relaunch with the same command (below); the checkpoints
resume the unfinished replicates.

## Setup

```bash
cd /home/user/cleverly-tmle
git fetch origin claude/project-thread-ehxpx0
git checkout claude/project-thread-ehxpx0
git reset --hard 34ed366          # local only; the run guard needs HEAD == pushed upstream
git status -s                      # must be empty
git rev-parse HEAD origin/claude/project-thread-ehxpx0   # both 34ed366... (if origin moved on, stop and report)
uv venv --python 3.13 && uv pip install -e ".[dev,docs]"   # skip if .venv exists and imports work
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
```

If `origin/claude/project-thread-ehxpx0` is ahead of 34ed366, check out a new local branch
`fix3-run` at 34ed366, push it as `fix3-run` (`git push -u origin fix3-run`), and run from it so
HEAD equals its pushed upstream.

## Run

```bash
OUT=/tmp/fix3-ssw-out-1   # a new empty directory outside the repo; use -2, -3 ... on each relaunch
mkdir -p $OUT
nohup .venv/bin/python tests/canonical/small_sample_wald/regenerate.py --output $OUT --jobs $(nproc --all) > /tmp/fix3-ssw-run-1.log 2>&1 &
echo $! > /tmp/fix3-ssw.pid
```

A declared run accepts only `--output`, `--jobs` and `--fresh`. Never pass `--fresh` (it discards
checkpoints). Expected wall time: about 2.7 h on 4 cores (10.2 core-hours, ±30%); `drtmle_v2`
dominates. Budget cap: 45 CPU-hours; if the run passes it, stop and report.

Poll: `ps -p $(cat /tmp/fix3-ssw.pid)`, `tail -n 5 /tmp/fix3-ssw-run-1.log` (in a separate
command, never piped from the run). On exit, check the exit status in the log's last lines.

## Relaunch after a stop

1. The run may have written primary artifacts into `tests/canonical/small_sample_wald/` before
   its property phase ended, and the run key hashes the tree. Move any untracked or modified
   files there out of the tree (`git status -s`, then move them to `/tmp/fix3-stale-<n>/`), and
   check `git status -s` is empty.
2. Relaunch with the same command and a new empty `--output` directory and log name.
3. Confirm the log reports reusing cached replicates (checkpoints under
   `~/.cache/cleverly/runs/small-sample-wald/<key>/checkpoints`).

## Results

After a clean exit, the run copies its artifacts into `tests/canonical/small_sample_wald/`.
Also copy by hand, if present in `$OUT`, the three files the publish step does not copy:
`property-failures.csv`, `property-failure-accounting.csv`, `property-failure-witnesses.parquet`
into `tests/canonical/small_sample_wald/`. Expected written files: replicates.parquet,
summary.csv, equivalence.csv, performance-tests.csv, property-replicates.parquet, properties.csv,
falsifiers.csv, primary-shipped.csv, manifest.json, run.log (plus the three failure files).

Commit every file the run wrote under `tests/canonical/small_sample_wald/`, with message
"Record the small-sample-wald declared run" and these trailers:

```
Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>
```

(plus the Claude-Session trailer your harness gives). Push to the branch you ran from
(`claude/project-thread-ehxpx0`, or `fix3-run`). If `git push` fails server-side ("commit_refs"),
push the files with the GitHub `push_files` tool. Do not open a PR.

## Report

To the Fix-3 thread via the coordinator: the result commit SHA and branch, wall time, exit status,
the count of failed fits per group (from property-failure-accounting.csv if present), and the
verdict lines printed at the end of the run log (copied verbatim). Do not interpret the results.
