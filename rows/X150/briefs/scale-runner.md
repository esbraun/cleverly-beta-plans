# X150 scale runner brief (run-only)

Runner: Sonnet 5.5, medium effort. Mechanical: no design judgment, no change to code, specs,
thresholds or seeds, no rerun to change a result. Report back to the X150 thread
("Audit point TMLE core targets").

## Setup

```bash
cd /home/user/cleverly-tmle && git fetch -q origin && git checkout -q 7fec4e78 && git status -s   # must be empty
uv venv --python 3.13 && uv sync --locked --extra dev && uv pip install catboost psutil
cd /home/user/cleverly-beta-plans && git fetch -q origin && git checkout -q 1d442be42314c81fc8e5d0dfc79cd84706990731   # plans branch claude/project-thread-epv1y8
nproc --all     # expect 4; one cell at a time
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=/home/user/cleverly-tmle/.venv/bin/python
SCRATCH=/tmp/audit-X150-runner
cd /home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06
```

Scratch: `/tmp/audit-X150-runner` (cell folders, logs). Nothing else is written outside the repo.

## Cells (in this order, sequentially; about 9 hours in all)

```bash
# 1. R2 (100k x 300, CatBoost): about 1.6 h
$PY -m harness ladder --route point_tmle --data '{"family": "point", "outcome": "binary"}' \
    --groups R2 --options '{"estimand": "ate"}' --out $SCRATCH/ate > $SCRATCH/ate-R2.stdout.log 2>&1
# 2. threads (thread_limit(4); n_jobs=4 with CatBoost on one thread): about 1.2 h
$PY -m harness ladder --route point_tmle --data '{"family": "point", "outcome": "binary"}' \
    --groups threads --options '{"estimand": "ate"}' --out $SCRATCH/ate > $SCRATCH/ate-threads.stdout.log 2>&1
# 3. three arms and continuous outcome at R1: about 35 min each
$PY -m harness cell ../../rows/X150/probes/scale/R1-arm3-ate.json --out $SCRATCH/opts/R1-arm3-ate > $SCRATCH/R1-arm3.stdout.log 2>&1
$PY -m harness cell ../../rows/X150/probes/scale/R1-cont-ate.json --out $SCRATCH/opts/R1-cont-ate > $SCRATCH/R1-cont.stdout.log 2>&1
# 4. default learner library, one cold fit, recorded only: up to 5 h budget
$PY -m harness ladder --route point_tmle --data '{"family": "point", "outcome": "binary"}' \
    --groups default --options '{"estimand": "ate"}' --out $SCRATCH/ate > $SCRATCH/ate-default.stdout.log 2>&1
```

Start each command with `nohup ... &` and poll it in the foreground.

## Keepalive (required)

The cloud machine restarts when a session sits idle, which kills background jobs. Keep the
session active for the whole run: foreground `timeout 540 bash -c 'until ...; do sleep 30; done'`
checks every few minutes, each printing one status line (process alive, cells finished, last
line of the stdout log). Never end the turn mid-run.

## Checkpoints and relaunch

- After each finished cell, and at least hourly, push the cell folders' `record.json`,
  `markers.jsonl` and `worker.log` (not data, not the learner call logs if over 1 MB) to the plans
  branch `claude/x150-scale-ckpt`, from a second worktree
  (`git worktree add /tmp/x150-ckpt -B claude/x150-scale-ckpt origin/main` once), under
  `rows/X150/scale-records/<cell folder>/`. Post each push's commit to the X150 thread.
- After a restart: redo Setup, copy the pushed records back into `$SCRATCH` (the same folder
  layout), and relaunch the same command. The ladder skips a cell whose `record.json` has the
  same spec hash and a final status; `error` and `killed` cells run again.
- A cell printed `LOADED` means another process competed: rerun it with `--rerun` once,
  with nothing else running.
- If `git push` fails server-side, push through the REST git data API (plans
  `guide/environment.md`).

## Where results go

The records on `claude/x150-scale-ckpt` are the result. When all cells are done, post the
printed lines of every cell to the X150 thread, then delete `$SCRATCH` and `/tmp/x150-ckpt`.
The X150 thread writes the tables.
