# Fix-21 rerun runner brief, batch 2 (2026-12-09)

PRIORITY: fix study (verdict-enabling reruns after Fix-21, cleverly-tmle #1082)

Declared reruns of the five remaining studies the Fix-21 fit window moved. Design check:
[rerun-design-review.md](rerun-design-review.md) (Opus medium, 2026-12-09), with its findings
fixed on the prep branch (shard keys for three records, the concrete carry gated on the draw
modules, the refuter's size cells at 1,000 trials) and those fixes reviewed. Mechanical: no
design judgment. Never change code, thresholds, seeds, tests or artifacts, never pass `--fresh`,
never rerun to change a result.

Each runner takes **one job** from the table below; the coordinator names it when it starts the
runner. Report to the row thread "Land X182 findings and owed reruns".

**Run commit (all jobs):** cleverly-tmle `cd52739c91` (the Fix-21 prep branch), frozen as branch
`claude/fix21-run2`. Never move that branch. Everywhere batch 1's text below says
`7f92b9e292` or `claude/fix21-run`, use `cd52739c91` and `claude/fix21-run2`.

| job | study (`D`) | command form | work | wall on 4 cores |
| --- | --- | --- | --- | --- |
| R | `refuter_calibration_continuous_survival` | plain | about 39 CPU-h | about 13 h |
| K | `continuous_survival_concrete` | special, below | Python side only; R rows carried | a few hours |
| P1..P3 | `continuous_survival` | `--shard i/3` | about 8 h per shard; needs about 11-16 GB RAM | about 8-12 h each |
| B1..B10 | `continuous_survival_bootstrap` | `--shard i/10` | about 60 CPU-h per shard | about 15 h each |
| X1..X8 | `continuous_survival_bootstrap_cross_fitted` | `--shard i/8` | about 62 CPU-h per shard | about 15.5 h each |

Check the module name `D` exists as `tests/canonical/$D/regenerate.py` at the run commit
(`ls tests/canonical | grep continuous_survival`); if a name differs, use the folder whose
`regenerate.py` declares that study and say so in the first report.

Order and placement: cloud for all. Start R, K and P1..P3 first (5 runners). Start B1..B10 and
X1..X8 when batch 1's runners have finished, to stay under the session cap (about 35); each
finishes within 16 h. If a P shard runs out of memory, report it; the row thread re-splits.

**Job K (concrete):** instead of `regenerate`, run

```bash
source /tmp/fix21-k/env.sh
nohup .venv/bin/python -m tests.canonical.continuous_survival_concrete.run_phase \
  --output /tmp/fix21-k/out \
  --carry-reference 00847e64d03ce17f1d9bb9f3bd559380008ca51c1593dfc47416c94b63915233 \
  --publish > /tmp/fix21-k/out.stdout.log 2>&1 &
echo $! > /tmp/fix21-k/run.pid
```

Do not pass `--r-cores` (it is refused with `--carry-reference`). It finishes like a plain job:
commit what it writes under `tests/canonical/continuous_survival_concrete/` to `claude/fix21-k`.

Batch 1's sections follow unchanged.

## Setup

```bash
cd /home/user/cleverly-tmle
git fetch origin
git checkout -B claude/fix21-run2 --track origin/claude/fix21-run2
git status -s                                 # must be empty
git rev-parse HEAD @{u}                       # both cd52739c91...
```

```bash
mkdir -p /tmp/fix21-$J
cat > /tmp/fix21-$J/env.sh <<ENV
cd /home/user/cleverly-tmle
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=.
export JOBS=\$(nproc --all)
ENV
source /tmp/fix21-$J/env.sh
uv sync --locked --extra dev                  # never `uv lock` or upgrade
git status -s                                 # still empty
.venv/bin/python -c "import cleverly; print(cleverly.__file__)"   # this checkout's src
```

## Run

Plain jobs (V, C, F):

```bash
source /tmp/fix21-$J/env.sh
nohup .venv/bin/python -m tests.canonical.$D.regenerate --output /tmp/fix21-$J/out --jobs $JOBS \
  > /tmp/fix21-$J/out.stdout.log 2>&1 &
echo $! > /tmp/fix21-$J/run.pid
```

Shard jobs (E*i*, L*i*), with `i` your shard and `k` = 4 (E) or 3 (L):

```bash
source /tmp/fix21-$J/env.sh
nohup .venv/bin/python -m tests.canonical.$D.regenerate --shard $i/$k --output /tmp/fix21-$J/out \
  --jobs $JOBS > /tmp/fix21-$J/out.stdout.log 2>&1 &
echo $! > /tmp/fix21-$J/run.pid
```

The first lines name the run scratch; put that path in your first report.

## Keepalive

Keep the session active for the whole run: a foreground check every 3 to 5 minutes, never end
the turn mid-run (an idle cloud session restarts and kills background jobs). Each check prints:

```bash
kill -0 $(cat /tmp/fix21-$J/run.pid) 2>/dev/null && echo alive || echo stopped; \
  find /tmp/fix21-$J/out ~/.cache/cleverly/runs -path '*checkpoints*' -type f 2>/dev/null | wc -l; \
  tail -1 /tmp/fix21-$J/out.stdout.log
```

At the first hourly checkpoint, compare progress with the table's wall estimate; if the run is on
track to take more than 1.5 times as long, tell the row thread once and keep going. A Python
traceback stops the run: report it, patch nothing.

## Checkpoints (hourly and at the end)

Push from a second worktree, never commit into the running tree. Plain jobs push the run scratch
(the path the driver printed); shard jobs push their `--output` folder, which holds the shard's
checkpoints and `shard.json`.

```bash
SRC=<run scratch (plain) or /tmp/fix21-$J/out (shard)>
git fetch -q origin; git worktree prune
git worktree add /tmp/fix21-$J-ckpt -B claude/fix21-$J-ckpt origin/claude/fix21-$J-ckpt 2>/dev/null \
  || git worktree add --detach /tmp/fix21-$J-ckpt cd52739c91
cd /tmp/fix21-$J-ckpt && git checkout -q -B claude/fix21-$J-ckpt
rm -rf $J && mkdir -p $J && cp -r $SRC/. $J/data/ && cp /tmp/fix21-$J/out.stdout.log $J/
git add -f -A $J && git commit -qm "Fix-21 $J checkpoint: $(find $J -type f | wc -l) files"
git push -q -u origin claude/fix21-$J-ckpt; git log --oneline -1; cd /home/user/cleverly-tmle
```

If a single file is over 95 MB, pack the folder into `tar` parts of 90 MB
(`tar -cf - -C $SRC . | split -b 90m - $J/data.tar.part-`) instead of copying it.

**After a restart:** redo Setup, restore `SRC` from the newest checkpoint commit
(`git archive origin/claude/fix21-$J-ckpt $J | tar -x -C /tmp/fix21-restore`), copy it back to
where it was, and relaunch the same command. A shard relaunches into the **same** `--output`; a
plain job relaunches with a new empty `--output` (`out-2`) and resumes from the run scratch. If
the driver refuses the scratch under another key, stop and report. Never `--fresh`.

## When it finishes

- **Plain jobs:** the driver copies the record into `tests/canonical/$D/` and exits, non-zero
  only on a failed gate (after copying). A failed gate is a reading for the row thread, not a
  reason to rerun.

  ```bash
  git status -s                               # only files under tests/canonical/$D/
  git checkout -b claude/fix21-$J             # from the run commit
  git add -f tests/canonical/$D && git commit -m "Fix-21: regenerate $D at cd52739c91"
  git push -u origin claude/fix21-$J
  ```

- **Shard jobs:** `shard.json` reports every key fitted. Push the final checkpoint. The row
  thread runs `--merge` from all shards' checkpoint branches.

Report: exit code, the last 20 lines of stdout, wall seconds (`run.log` or `shard.json`), the
branch and commit. Do not open a PR.
