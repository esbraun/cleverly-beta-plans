# X164 runner brief: alarm A1 declared study (SDR and LTMLE, five-node repeated law)

Run-only, Sonnet medium. Do not change code, the plan, thresholds, seeds, the reader or the
driver; do not rerun a finished chunk to change its number. Report back to the X164 thread
("Deliver audit row X164"). Declaration: `rows/X164/studies/A1-plan.md` (Rev 5, on plans main once
this brief's PR merges).

## What runs

`rows/X164/studies/a1_driver.py` fits in-sample and 5-fold cross-fitted `SDR` and `LTMLE` on one
draw per seed, in chunks of 100 replicates. Three runners split the declared rungs:

| runner | rungs (driver arguments) | results branch | expected wall (4 cores) |
| --- | --- | --- | --- |
| A1-a | `--n 32000 --seeds 220000:224000` | `claude/x164-a1-a` | about 3 h |
| A1-b | `--n 2000 --seeds 200000:203000`, then `--n 8000 --seeds 210000:213000` | `claude/x164-a1-b` | about 1.5 h |
| A1-c | `--law dense --n 2000 --seeds 240000:246000`, then `--law dense-never --n 2000 --seeds 250000:256000` | `claude/x164-a1-c` | about 1.7 h |

The conditional rungs (law5 n = 128,000, seeds 230000:232000; dense and dense-never n = 8,000,
seeds 260000:266000 and 270000:276000) are NOT run now. The X164 thread asks for them only if the
first read routes there.

## Setup

```bash
cd /home/user/cleverly-tmle && git fetch origin main && git checkout 6547af18
uv venv --python 3.13 && uv sync --locked --extra dev
PY=/home/user/cleverly-tmle/.venv/bin/python
cd /home/user/cleverly-beta-plans && git fetch origin main && git checkout -B x164-a1 origin/main
git worktree add /tmp/x164-a1-push -B claude/x164-a1-X origin/main   # X = a, b or c
cd rows/X164/studies
OUT=/tmp/x164-a1/out
mkdir -p $OUT
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
```

PIN: cleverly-tmle commit `6547af18` (main, 2026-12-09 06:29Z). Use `nproc --all` jobs (the
driver's default). Scratch: `/tmp/x164-a1` and `/tmp/x164-a1-push` (delete both at the end).

## Command (resumable)

```bash
nohup $PY a1_driver.py ARGS --out $OUT > /tmp/x164-a1/run.log 2>&1 &
```

with `ARGS` from the table (runners b and c: run the second rung after the first prints
`DONE`, with the same `--out`). A finished chunk is never refit, so after any restart rerun the
setup and the same command unchanged; it resumes at the next unfinished chunk.

## Keep the session alive and wait

Cloud machines restart when a session sits idle, killing background jobs. Never end the turn
while the driver runs. Wait with the plans tool, one call per hour, Bash timeout 3,300,000 ms:

```bash
$PY /home/user/cleverly-beta-plans/tools/wait_run.py --pid $(pgrep -f a1_driver.py | head -1) \
  --log /tmp/x164-a1/run.log --max-minutes 50 --checkpoint-every 30 \
  --progress-cmd "ls $OUT/chunks | wc -l" --checkpoint-cmd "bash /tmp/x164-a1/ckpt.sh"
```

On `running`, call it again. On `stopped`, read the log tail, rerun the same driver command, and
go on waiting. On `ckpt-failed`, run the checkpoint by hand to see why. Report only at the finish
or on a failure you cannot recover from.

## Checkpoints and results

`/tmp/x164-a1/ckpt.sh` (write it once):

```bash
set -e
mkdir -p /tmp/x164-a1-push/rows/X164/studies/a1-results/chunks
cp $OUT/chunks/*.csv /tmp/x164-a1-push/rows/X164/studies/a1-results/chunks/ 2>/dev/null || true
cp $OUT/failed-*.csv /tmp/x164-a1-push/rows/X164/studies/a1-results/ 2>/dev/null || true
cd /tmp/x164-a1-push && git add -f rows/X164/studies/a1-results \
  && (git diff --cached --quiet || git commit -qm "X164 A1 runner X: checkpoint") \
  && git push -q -u origin claude/x164-a1-X
```

(substitute `$OUT` and `X` literally in the file). At the end, once every rung of the runner has
printed `DONE`: gzip each `$OUT/fits-*.csv` into `rows/X164/studies/a1-results/` of the push
worktree (`gzip -c F > .../F.gz`), delete the `chunks/` folder there (the fits files hold the same
rows), `git add -f` the `.gz` files (plans `.gitignore` excludes `*.gz`), commit
"X164 A1 runner X: results", push, and open a plans PR from `claude/x164-a1-X` into main titled
"X164 A1 results (runner X)", assigned to esbraun. Do not merge it; the X164 thread merges after
reading. If `git push` fails server-side ("commit_refs"), push through the REST git data API
(plans `guide/environment.md`).

Report to the X164 thread: the PR link, each rung's replicate count, the number of failed
replicates (rows in `failed-*.csv`), and the wall time. Then delete `/tmp/x164-a1` and remove the
worktree (`git worktree remove --force /tmp/x164-a1-push`).
