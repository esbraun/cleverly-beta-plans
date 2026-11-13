# PRIORITY: fix study. Runner brief: `learned-rule-arms` rerun (Fix-3 PR 2)

Run exactly this brief. No design judgment: do not change code, thresholds, seeds, tests or
artifacts, and never rerun to change a result. Report back to the Fix-3 thread ("Fix small-strata
Wald intervals") through the coordinator when done or blocked.

This is a declared rerun of `learned-rule-arms` under the package's logit interval of a bounded
mean, with the policy `reporting`, declared at cleverly-tmle commit `cb534e6`.

## Machine and keepalive

Cloud runner machines restart when a session sits idle, which kills background jobs. Keep the
session active for the whole run: start the run in the background with its log redirected to a
file, then poll in the foreground (sleep a minute or two, check the log and the process), and
never end your turn mid-run. After any restart, relaunch with the same command (below) and a new
empty `--output`.

## Setup

```bash
cd /home/user/cleverly-tmle
git fetch origin claude/project-thread-ehxpx0
git checkout claude/project-thread-ehxpx0
git reset --hard cb534e6          # local only; the run guard needs HEAD == pushed upstream
git status -s                      # must be empty
git rev-parse HEAD origin/claude/project-thread-ehxpx0   # both cb534e66deae... (if origin moved on, see below)
uv venv --python 3.13 && uv pip install -e ".[dev,docs]"   # skip if .venv exists and imports work
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
nproc --all                        # JOBS below is this number
```

If `origin/claude/project-thread-ehxpx0` is ahead of cb534e6, check out a new local branch
`fix3-arms-run` at cb534e6, push it (`git push -u origin fix3-arms-run`), and run from it so HEAD
equals its pushed upstream.

## Run

```bash
OUT=/tmp/fix3-arms-out-1   # a new empty directory outside the repo; use -2, -3 ... on each relaunch
JOBS=$(nproc --all)
nohup .venv/bin/python -u -m tests.canonical.learned_rule_arms.regenerate --jobs $JOBS --output $OUT > /tmp/fix3-arms-run-1.log 2>&1 &
echo $! > /tmp/fix3-arms.pid
```

A declared run accepts only `--output`, `--jobs` and `--fresh`, and refuses to start unless the
tree is clean, HEAD equals its upstream and every thread variable is 1. Do not pass
`--replicates` (that is a smoke run) and do not pass `--fresh`. Expected wall time: about 8 to 10
minutes on 4 cores (the first run took 498 s; 6,800 fits, about 2,000 core-seconds). Budget cap:
2 CPU-hours; if the run passes it, stop and report.

Poll: `ps -p $(cat /tmp/fix3-arms.pid)`, `tail -n 5 /tmp/fix3-arms-run-1.log` (in a separate
command, never piped from the run). On exit, check `exit code` in the run log's last lines.

The policy is `reporting`: a red cell is published, not refused, so the run is expected to exit 0
with one red property cell (`conservative_coverage/missing_quadratic__declared`). That is the
declared outcome, not a reason to rerun.

## Relaunch after a stop

1. If the run copied any files into `tests/canonical/learned_rule_arms/` before it stopped, move
   every modified or untracked file there out of the tree (`git status -s`, then move them to
   `/tmp/fix3-arms-stale-<n>/`), and restore tracked ones with
   `git checkout -- tests/canonical/learned_rule_arms`. `git status -s` must be empty.
2. Relaunch with the same command and a new empty `--output` directory and log name.

## Results

After the run, the declared run form copies the record from `$OUT` into
`tests/canonical/learned_rule_arms/` itself. Expected changed files there: `replicates.parquet`,
`summary.csv`, `equivalence.csv`, `performance-tests.csv`, `property-replicates.parquet`,
`properties.csv`, `harness.csv.gz`, `manifest.json`, `run.log`. If `$OUT` also holds any of
`failures.csv`, `failure-accounting.csv`, `property-failures.csv`,
`property-failure-accounting.csv` or `property-failure-witnesses.parquet` and they are not in
the study directory, copy them in by hand.

Check `git status -s` lists only files under `tests/canonical/learned_rule_arms/`. Commit every
file the run wrote there, and nothing else, with this message:

```
Record the learned-rule-arms declared run under the shipped logit interval

Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>
```

(plus the Claude-Session trailer your harness gives). Push to the branch you ran from
(`git push origin HEAD:claude/project-thread-ehxpx0`, or `fix3-arms-run`); never force. If
`git push` fails server-side ("commit_refs"), push the same files to that branch with the GitHub
`push_files` tool. Do not open a PR.

## Report

To the Fix-3 thread via the coordinator:

- the result commit SHA and branch, the wall time and exit code from `run.log`;
- the primary row from `performance-tests.csv`: `bias_ci_lower`, `bias_ci_upper`, `bias_margin`,
  `coverage`, `coverage_ci_lower`, `se_ratio`, `se_ratio_ci_lower`, `se_ratio_ci_upper`, `passed`;
- every row of `properties.csv` (all nine cells, positives, controls and diagnostics):
  `property`, `cell`, `role`, `replicates`, `failed_replicates`, `bias_ci_lower`,
  `bias_ci_upper`, `bias_margin`, `coverage`, `coverage_ci_lower`, `coverage_ci_upper`,
  `se_ratio`, `se_ratio_ci_lower`, `se_ratio_ci_upper`, `passed`, `property_passed`, printed
  with

  ```bash
  .venv/bin/python -c "import pandas as pd; c=['property','cell','role','replicates','failed_replicates','bias_ci_lower','bias_ci_upper','bias_margin','coverage','coverage_ci_lower','coverage_ci_upper','se_ratio','se_ratio_ci_lower','se_ratio_ci_upper','passed','property_passed']; print(pd.read_csv('tests/canonical/learned_rule_arms/properties.csv')[c].to_string())"
  ```

- the count of failed fits and the verdict lines at the end of the run log, copied verbatim.

Do not interpret the results.

## Expected state and stop conditions (added after the round-2 review)

- At cb534e6, five tests in `tests/unit/test_red_cell_ledger.py` and the learned-rule-arms manifest test fail. That is expected: the result commit clears them. Do not try to fix them.
- Expected result: `conservative_coverage/missing_quadratic__declared` reads coverage 0.9375 with lower limit 0.9173 and fails; every other cell passes; estimates and SEs equal the first run's bit for bit. If that cell passes, or any estimate or SE differs from the committed first-run `replicates.parquet` / `property-replicates.parquet`, stop before committing and report to the Fix-3 thread.
