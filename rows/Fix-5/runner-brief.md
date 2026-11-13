# PRIORITY: fix study

Runner brief: Fix-5, study `mtp-policy-variance` (DRAFT: not queued until the declaration commit
below is filled in and pushed).

## What and where

- Repository: `cleverly-tmle`. Branch: `claude/project-thread-rjlmr8`.
- Commit: **`<DECLARATION-COMMIT>`**, the declaration commit. Run exactly this commit.
  The run guard refuses to start unless the tree is clean and `HEAD` equals its pushed upstream.
- Study: `mtp-policy-variance`. Its publication policy is `gated`. It is Python only: no
  comparator, no container, no R phase.
- Driver: `tests/canonical/mtp_policy_variance/regenerate.py`, the declared run form of
  `tests/canonical/declared_run.py`.
- Cells:
  - the 8 coverage twins at R = 1,600 (pending) (primary phase);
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
git reset --hard <DECLARATION-COMMIT>   # only if the local branch is behind; HEAD must equal origin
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

Report both wall times. This VM measured the smoke at 36 s (primary) and 140 s (properties) with 2 jobs, under a load of about 6 on 4 vCPUs. The ratio
of the two times calibrates this machine's per-core speed for the budget below.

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
`tests/studies/mtp_policy_variance_pilot.csv.gz`), under contention.

**Pending:** the replication counts below are the planned ones. The pilot sizing rule has not
met its target (see `progress.md`, 2026-11-13), so the counts and this table change before the
declaration commit.

| part | R | s per fit | CPU-h |
| --- | ---: | ---: | ---: |
| `policy_variance`, `pricing_*_tau5` | 2,600 | 1.9 | 2.7 |
| `policy_variance`, `pricing_*_tau2` | 4,400 | 0.7 | 1.7 |
| `policy_variance`, `boundaries_*_p4` | 1,000 | 2.7 | 1.5 |
| `policy_variance`, `pricing_learned_*_tau5` (reporting; idle timing) | 1,000 | 2.1 | 1.2 |
| `policy_calibration`, `p4_*` | 2,800 | 2.0 | 3.2 |
| `interval_calibration`, `p4` twins at 104,400 | 3,600 | 1.6 | 3.3 |
| `interval_calibration`, `p5` twins at 6,400 | 3,600 | 3.1 | 6.2 |
| `interval_calibration`, `up_oracle_tau5` twin | 3,600 | 0.2 | 0.2 |
| `reporting_calibration`, `up_learned_classifier_tau5` twin (idle timing) | 3,600 | 0.5 | 0.5 |
| `sdr_default_pseudo` (idle timing) | 600 | 34.1 | 5.7 |
| `tail_option`, large twins with the option (idle timing) | 400 | 6.5 to 16.9 | 5.0 |
| primary twins (tau3 and atom with the option; idle timing for those) | 1,600 | 1.0 to 5.2 | 8.0 |

Measured total at the planned counts: 39 CPU-hours. With a 25% margin: 49 CPU-hours. At 16 jobs
that is about 3 hours of wall time.

Stop and report if the run passes twice the margin total, or if any worker exceeds 2 GB.
