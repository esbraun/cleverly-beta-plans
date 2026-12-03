# X132 P0 runner brief (2026-12-03)

Pilot P0 of `inverse-weight-calibration` (plan rev 8, section 5.2). Not a registered or declared
run: no run guard, no `regenerate.py`. Mechanical; no design judgment.

**Report to:** the row thread "Deliver roadmap row X132". **Never** change code, thresholds,
seeds, laws or tests, and never rerun anything to change a result. A traceback stops the run:
report it to the row thread, do not patch.

**Placement.** One cloud runner, 4 vCPU (local queue not needed: Python only, no R).
Work, measured on a 4-vCPU cloud machine at commit below (smoke, 4 workers, seconds per key):
fit-large 2.08 (2,000 keys), bal-L0 0.82 (2,000), fit-LH 3.1 (300), fit-L0-oracle 0.48 (1,000),
fit-L0-logit 0.59 (500), fit-L2 0.39 (300), fit-L1 0.12 (1,500), statistic-alone groups 0.01 to
0.02 (32,000 keys), population part about 2 minutes (pop-L2: 56 population fits at 1.5 s; each pop-L1 1 s). Total about 2.4 CPU-hours, about 40 minutes on
4 cores, plus about 1 hour to set up and push. Not sharded (the command takes `--shard i/k`; each
shard into its own `$O`, then one `merge` over all directories).

## Setup

```bash
cd /home/user/cleverly-tmle
git fetch origin
git checkout -B claude/x132-p0 81a3446a398141b32b5d958534f53f5b13ea2660   # from claude/project-thread-nzzhpp
git push -u origin claude/x132-p0
git status -s          # must be empty
J=$(nproc --all)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=.
mkdir -p /tmp/x132-p0
O=/tmp/x132-p0/run      # outside the repo; stdout goes beside it ($O.stdout.log), never into it
P=tests.studies.inverse_weight_calibration_pilot
```

## Run: three parts, in this order

The `fits` part reads `pop-L2`'s chunk (P0-f's chosen interaction) from `$O` and refuses
without it, so run the parts one after another, each to completion:

```bash
nohup .venv/bin/python -m $P run --output $O --jobs $J --part population >> $O.stdout.log 2>&1 &
# when run.log's last line reads "finished part=population 4/4":
nohup .venv/bin/python -m $P run --output $O --jobs $J --part alone >> $O.stdout.log 2>&1 &
# when it reads "finished part=alone 216/216":
nohup .venv/bin/python -m $P run --output $O --jobs $J --part fits >> $O.stdout.log 2>&1 &
# done when it reads "finished part=fits 226/226"
```

Chunk counts: population 4 (one key each; `pop-L2` is the slowest), alone 216, fits 226.

**Keepalive.** Cloud machines restart when a session sits idle. Keep the session active for the
whole run with foreground sleep-and-check polling every 3 to 5 minutes; never end the turn
mid-run. Each check prints one line:

```bash
pgrep -f inverse_weight_calibration_pilot >/dev/null && echo alive || echo stopped; tail -1 $O/run.log
```

`run.log` lines read `done <k>/<total> <group> <first>-<stop> <seconds>s`.

## Checkpoints, pushes and resume

- Each finished chunk is `$O/chunks/<group>__<first>-<stop>.parquet`, written atomically.
- At least hourly and after each finished part, push the chunks to `claude/x132-p0-ckpt` from a
  second worktree (never commit into the running tree):

  ```bash
  git worktree add /tmp/x132-ckpt -B claude/x132-p0-ckpt origin/claude/x132-p0 2>/dev/null || true
  mkdir -p /tmp/x132-ckpt/p0/chunks && cp $O/chunks/*.parquet $O/run.log /tmp/x132-ckpt/p0/chunks/
  cd /tmp/x132-ckpt && git add p0 && git commit -qm "X132 P0 checkpoint $(ls p0/chunks | wc -l) files" && git push -q origin claude/x132-p0-ckpt; cd -
  ```

  Post each push's commit to the row thread. If `git push` fails server-side ("commit_refs"), push
  through the REST git data API (guide `environment.md`, cloud sessions).
- After a restart: recreate `$O/chunks/` from `p0/chunks/*.parquet` of `claude/x132-p0-ckpt`, then
  rerun the Run command of the unfinished part into the same `$O`. It skips every finished chunk
  (its log line reads `start part=<part> ... todo=<remaining> of <total>`).

## Finish

```bash
.venv/bin/python -m $P merge --output /tmp/x132-p0/merged $O
.venv/bin/python -m $P summary --output /tmp/x132-p0/merged
```

`merge` refuses a missing or doubled chunk; `summary` writes
`/tmp/x132-p0/merged/p0-summary.json` (every gate read by code) and prints one line with the
decisions (floor, L1 interaction, sigma_b, L2 interaction) and the stop list. In the second
worktree on branch `claude/x132-p0`, copy `p0-summary.json` to
`tests/studies/inverse_weight_calibration_p0.json` (the committed artifact path the design test
reads) and `p0-records.parquet`, `run.log`, `$O.stdout.log` to `p0/`; commit, push, and report
the commit and the printed line to the row thread. Do not edit any other file, do not open a PR;
the row thread reads the gates and writes the declaration.
