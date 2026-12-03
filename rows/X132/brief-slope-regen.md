# X132 slope-warning regeneration runner brief (2026-12-03)

Plan rev 8, section 5.4: regenerate the `calibration-slope-warning` property cells after the
joined Bonferroni family (`NuisanceDiagnostics._family_size`, slopes plus tested inverse-weight
members). This work is mechanical and needs no design judgment.

**Report to:** the row thread "Deliver roadmap row X132".

- **Never** change code, thresholds, seeds, laws or tests.
- Never rerun anything to change a result.
- If you hit a traceback or a refusal, stop the run and report it to the row thread. Do not patch anything.
- Never pass `--fresh` or `--allow-failures`.

## What moves and why

On every slope law, a binary fit with the known outcome now tests m = 4 models instead of 2. I
measured this on 20 fits per law. That moves the slope rule's two-sided Bonferroni critical value
from 2.2414 to 2.4977.

**Cells that move: the 7 `__rule` cells.** Their `rejected` value moves through the critical
value, and their `covered` value moves through `rule_covers`.

- `warning_rate`: `calibrated_weak`, `calibrated_strong`, `correct_weak`,
  `correct_nested_weak`, `randomized`.
- `power`: `overconfident_moderate`, `underconfident_strong`.

**Cells that keep their verdicts: the 4 `fixed_band` controls.** These are `calibrated_weak`,
`correct_weak`, `correct_nested_weak` and `randomized`.

- They read the pooled pre-RM15 band, which is unchanged, so their `rejected` values do not move.
- Their `covered` column is rewritten through `rule_covers`, but their verdicts read only
  `rejected`.

**The primary does not move.** The primary `replicates.parquet` (critical value 1.959964) is
reused with `--reuse-subject`. The study has no reference process.

**Gate risk is low.** The same fits face a larger critical value, so a fit that did not warn
before still does not warn. The `warning_rate` ceilings cannot newly fail. The `power` floors
could only lose warnings, but at 2.4977 the committed estimates and SEs still give a power of
1.0 on both laws.

## Placement and budget

Use one cloud runner with 4 vCPU. The run is Python only, with no R and no Docker.

- **Measured CPU:** I measured 0.025 to 0.03 s per property fit plus read, serially, at the commit
  below (20 fits on each of the 7 laws).
- **Work:** 70,000 property fits (7 laws x 10,000; the `fixed_band` controls read the same fits).
- **Estimate:**
  - about 0.6 CPU-hours of fits;
  - about 0.8 CPU-hours with summaries, bootstraps and artifact writing;
  - about 15 to 20 minutes wall time on 4 cores, plus about 45 minutes to set up and push.
- **Budget check:** if the run is on track for more than 1.5 times this estimate, post that to the
  row thread and keep running.

## Setup

```bash
cd /home/user/cleverly-tmle
git fetch origin
git checkout -B claude/x132-slope-regen 34e3ca96cca0ca9fe98cbea960d38587f999feea   # from claude/project-thread-nzzhpp
git push -u origin claude/x132-slope-regen
git status -s          # must be empty; HEAD must equal its upstream
J=$(nproc --all)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=.
O=/tmp/x132-slope/run-1   # a new empty directory outside the repo
mkdir -p $O
```

## Run

```bash
nohup .venv/bin/python -m tests.canonical.calibration_slope_warning.regenerate \
    --reuse-subject --jobs $J --output $O > $O.log 2>&1 &
```

- Always pass `--output` outside the repository. **The relaunch trap:**
  - The resume key includes the tree's state, and a dirty tree adds a digest of its diff.
  - A run that writes into `tests/canonical/calibration_slope_warning/` and then dies leaves the
    tree dirty.
  - A relaunch from that tree gets a new key and a new scratch directory. It loses every
    checkpoint, or the guard refuses it.
- The log prints `run scratch: <path>`, under `~/.cache/cleverly/runs/calibration-slope-warning/`.
  Its `checkpoints/` subdirectory holds the per-replicate checkpoints. Record the path.

**Keepalive.** Cloud machines restart when a session sits idle. Never end your turn while the run
is alive. Poll in the foreground with sleep-and-check every 3 to 5 minutes, and print one line per
poll:

```bash
pgrep -f calibration_slope_warning.regenerate >/dev/null && echo alive || echo stopped; \
  ls <scratch>/checkpoints 2>/dev/null | wc -l; tail -n 1 $O.log
```

## Checkpoints, pushes and resume

**Checkpoint pushes.** At least every 30 minutes, push the scratch's `checkpoints/` and `$O.log`
to `claude/x132-slope-regen-ckpt`. Push from a second worktree, and never commit into the running
tree:

```bash
git worktree add /tmp/x132-slope-ckpt -B claude/x132-slope-regen-ckpt origin/claude/x132-slope-regen 2>/dev/null || true
mkdir -p /tmp/x132-slope-ckpt/run-checkpoints && cp -r <scratch>/checkpoints $O.log /tmp/x132-slope-ckpt/run-checkpoints/
cd /tmp/x132-slope-ckpt && git add -f run-checkpoints && git commit -qm "X132 slope regen checkpoint" && git push -q origin claude/x132-slope-regen-ckpt; cd -
```

- Post each push's commit to the row thread.
- If `git push` fails server-side ("commit_refs"), push through the REST git data API (guide
  `environment.md`, cloud sessions).

**After a machine restart:**

1. Run the Setup block again, at the same commit.
2. Restore `run-checkpoints/checkpoints/` from `claude/x132-slope-regen-ckpt` to the same
   `<scratch>/checkpoints` path. The path depends only on the run key, so it is the same on any
   machine.
3. Run `git status -s`. It must print nothing.
4. Relaunch the identical command with a **new empty** `--output`, for example
   `/tmp/x132-slope/run-2`. `--jobs` may differ.
5. Confirm that the log reports the reused checkpoints.

## Finish

The run ends by writing its artifacts and manifest into `$O`.

1. In the second worktree, switch to branch `claude/x132-slope-regen`.
2. Copy every file the run wrote into `tests/canonical/calibration_slope_warning/`:
   - `manifest.json`, `properties.csv`, `property-replicates.parquet`, `summary.csv`,
     `performance-tests.csv`, `equivalence.csv`, `replicates.parquet`;
   - any failure files it wrote.
   - Do not touch any other path.
3. Run `git status -s`. Only that directory may change. `replicates.parquet` should be unchanged.
4. Commit with your own trailers, push to `claude/x132-slope-regen`, and report three things to
   the row thread:
   - the commit;
   - each `__rule` cell's old and new `rejected` rate, read from `properties.csv`;
   - the verdicts.
5. Do not edit any README, doc or study module, and do not open a PR. The row thread writes the
   prose (the README still says "each fit tests two models").

## Smoke at the code commit

Not run, by instruction. The command reads only committed study code, and `--reuse-subject` was
checked against the CLI at `34e3ca96`.
