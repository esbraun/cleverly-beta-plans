# PRIORITY: fix study

Runner brief: Fix-5, study `mtp-policy-variance` (declaration commit `a1c62db0`, pushed).

> On the local Windows checkout, read `.venv/bin/python` as `.venv/Scripts/python` throughout (Git Bash).

## What and where

- Repository: `cleverly-tmle`. Branch: `claude/project-thread-rjlmr8`.
- Commit: **`a1c62db0`** (full hash `a1c62db0601796d5c61b2c8ee14f77d075043f32`), the declaration commit. Run exactly this commit.
  The run guard refuses to start unless the tree is clean and `HEAD` equals its pushed upstream.
- Study: `mtp-policy-variance`. Its publication policy is `gated`. It is Python only: no
  comparator, no container, no R phase.
- Driver: `tests/canonical/mtp_policy_variance/regenerate.py`, the declared run form of
  `tests/canonical/declared_run.py`.
- Cells:
  - the 8 coverage twins at R = 1,800 (primary phase);
  - the property families `policy_variance`, `policy_calibration`, `interval_calibration`,
    `reporting_calibration`, `sdr_default_pseudo` and `tail_option`.

  `tests/studies/mtp_policy_variance_properties.py` lists each one (`FIT_SETS`, `REPLICATES`).
- The declared reading, including the red-cell reading, is the module docstring of
  `tests/studies/canonical_mtp_policy_variance.py`.

## Flags: why `--output` and `--jobs` only

A declared run takes only `--output` (a new, empty directory outside the repository), `--jobs`
and `--fresh`. It refuses every other flag, `--cache` and `--reference-jobs` included.

This study has no reference implementation, so it has nothing for `--reference-jobs` to run
and no reference cache for `--cache` to name. The declared form therefore needs neither.

Do not add `--replicates`: a run with it is a smoke run, which skips the property phase and
publishes nothing.

## Environment

```bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
       VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
nproc --all          # JOBS below is this number
```

The guard refuses to start unless every thread variable is 1. Memory stays below 1 GB per
worker; the largest fits are 104,400 rows.

## Commands

### 1. Check out the commit and confirm a clean tree

```bash
cd cleverly-tmle
git fetch origin
git checkout claude/project-thread-rjlmr8
git reset --hard a1c62db0   # only if the local branch is behind; HEAD must equal origin
git status -s                           # must print nothing
.venv/bin/python -c "import cleverly, sys; print(cleverly.__file__)"   # must be this tree's src/
```

### 2. Smoke run (timed; required before the declared run)

```bash
SMOKE=$(mktemp -d "$HOME/mtp-policy-variance-smoke-XXXX")
time .venv/bin/python tests/canonical/mtp_policy_variance/regenerate.py \
    --replicates 2 --output "$SMOKE" --jobs "$(nproc --all)"
time .venv/bin/python -c "from tests.studies import mtp_policy_variance_properties as m; \
    r = m.generate_property_rows(n_jobs=$(nproc --all), budget=2); print(len(r))"
```

Report both wall times. This VM measured the smoke at `a1c62db0` at 28 s (primary)
and 101 s (properties) with 2 jobs on 4 vCPUs. The ratio of the two times calibrates
this machine's per-core speed for the budget below.

Expected outcomes, in order:

1. The primary smoke prints `--replicates 2 is not the declared 1800, so the property study is
   skipped`, writes every artifact into `$SMOKE` (`replicates.parquet`, `summary.csv`,
   `coverage-controls.csv`, `manifest.json`), then exits with status 1 and a
   `RuntimeError` whose text holds two blocks, in this order:
   `independent performance gates failed:` (the 14 gated twin rows: a coverage lower bound on
   2 replicates cannot reach 0.90) and then `coverage-floor control gates failed:` (the 14
   control rows: a control cannot fail as required on 2 replicates). Both are expected.
2. The property smoke prints `188` and exits 0.

That `RuntimeError` traceback is the expected one. Any other block, traceback or exit status, or a
missing artifact, is a stop-and-report.

### 3. Declared run

```bash
OUT="$HOME/study-runs/mtp-policy-variance-$(date -u +%Y%m%dT%H%MZ)"
mkdir -p "$OUT"
nohup .venv/bin/python tests/canonical/mtp_policy_variance/regenerate.py \
    --output "$OUT" --jobs "$(nproc --all)" > "$OUT.console.log" 2>&1 &
echo $! > "$OUT.pid"
```

The driver prints its scratch path and its checkpoint path. Record both in the queue row and
keep them until the PR merges.

## Keepalive

Keep the session active for the whole run. Poll in the foreground every few minutes
(`sleep 240; tail -3 "$OUT.console.log"; kill -0 $(cat "$OUT.pid")`). Never end the turn
while the run is going. If the machine restarted, resume from the checkpoints (next section).

## Checkpoints and relaunch

- The primary phase and the property loop checkpoint every finished key, so a stopped run
  resumes.
- To relaunch, run the same command with a **new, empty** `--output`. `run.log` records what
  it reused. Do not pass `--fresh` unless told to: it discards the checkpoints.
- **Relaunch trap.** A regenerate run can leave primary artifacts under
  `tests/canonical/mtp_policy_variance/` before its property phase ends, and the run key hashes
  the tree. Before relaunching:
  1. move any untracked files under that directory out of the tree;
  2. check that `git status -s` prints nothing;
  3. after relaunch, confirm that the log says the cached primary phase is reused.

## Where results go

- The driver writes everything into `$OUT`: the artifacts, `manifest.json` and `run.log`.
- It then copies them into `tests/canonical/mtp_policy_variance/`.
- A gated verdict that fails still copies the record, then exits with the driver's error.
  Report that error verbatim. Do not rerun to change a verdict.
- Commit the copied files on the branch with the message
  `Record the mtp-policy-variance run`, plus the session trailers, and push.
- **Push fallback.** If `git push` fails server-side (`commit_refs`), push the same files with
  the GitHub `push_files` tool to the same branch.
- Then set the queue row to `done <artifact commit>` (or `failed <reason>`), and post the
  console log's last 50 lines and both smoke times in the row thread.

## Budget

This VM measured the per-fit seconds in the committed pilot (`seconds` column of
`tests/studies/mtp_policy_variance_pilot.csv.gz`, 400 to 3,000 draws per set), under contention.
Rows marked "idle timing" were not piloted with the option and use the planner's idle timings.
The replication counts are `REPLICATES` and `PRIMARY_REPLICATES` at `a1c62db0`, which the design
test recomputes from the pilot.

| part | R | s per fit | CPU-h |
| --- | ---: | ---: | ---: |
| `policy_variance`, `pricing_*_tau5` | 6,000 | 1.9 | 6.3 |
| `policy_variance`, `pricing_*_tau2` | 3,600 | 0.7 | 1.4 |
| `policy_variance`, `boundaries_*_p4` | 3,600 | 2.7 | 5.4 |
| `policy_variance`, `pricing_learned_*_tau5` (reporting; idle timing) | 1,000 | 2.1 | 1.2 |
| `policy_calibration`, `p4_*` | 3,600 | 2.0 | 4.1 |
| `interval_calibration`, `p4_twin` / `p4_sdr_twin` at 104,400 | 4,800 / 4,000 | 1.6 | 3.9 |
| `interval_calibration`, `p5_twin`, `p5_sdr_twin` at 6,400 | 4,000 each | 3.2 / 3.8 | 7.7 |
| `interval_calibration`, `up_oracle_tau5_twin` | 6,400 | 0.2 | 0.3 |
| `reporting_calibration`, `up_learned_classifier_tau5_twin` (idle timing) | 6,400 | 0.5 | 0.8 |
| `sdr_default_pseudo` (idle timing) | 1,200 | 34.1 | 11.4 |
| `tail_option`, large twins with the option (idle timing) | 400 | 6.5 to 16.9 | 5.0 |
| primary twins (tau3 and atom with the option; idle timing for those) | 1,800 | 1.0 to 5.2 | 9.0 |

Measured total: 57 CPU-hours. With a 25% margin: 72 CPU-hours. At 16 jobs that is about 3.6
hours of wall time, 4.5 with the margin.

**Stop rule.** Stop and report if the run is still going after **9 hours of wall time** (twice
the margin), or if any worker exceeds 2 GB of memory.

## Study queue row (drafted; the coordinator adds it to `TRACKER.md`)

| # | row / study | branch @ commit | command | budget | reading | status |
| ---: | --- | --- | --- | --- | --- | --- |
| 58 | Fix-5 / `mtp-policy-variance` (PRIORITY: fix study) | `claude/project-thread-rjlmr8` @ `a1c62db0` | `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 .venv/bin/python tests/canonical/mtp_policy_variance/regenerate.py --output "$HOME/study-runs/mtp-policy-variance-<UTC stamp>" --jobs 16`, after the smoke of `rows/Fix-5/runner-brief.md` | 57 CPU-h measured, 72 with margin; about 4.5 h wall at 16 jobs; stop at 9 h | module docstring of `tests/studies/canonical_mtp_policy_variance.py` (red-cell reading) | `queued` |

The status moves to `running <PID> <start>`, then `done <artifact commit>` or
`failed <reason>`.
