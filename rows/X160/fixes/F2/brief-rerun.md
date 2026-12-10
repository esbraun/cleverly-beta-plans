# X160-F2 runner brief: rerun cells that confirm the keep_fits fix

Run-only. Do not change code, specs, thresholds, seeds or the routes, and do not rerun a finished
cell to change its number. Report once, at the end or on a failure you cannot recover from, to
the thread "Work through unclaimed audit rows" (X160).

## Pass 3 (current): four report cells with the fixed measure

Status: ready. Same pin as pass 2 (cleverly-tmle 04d99a5e); the route's `measure` stage now
times each standalone pick on a fresh assessment cache and records `report_end_rss`,
`cache_bytes`, `cache_fits`, `cache_designs`, `live_peaks` and `rss_deltas`. Judged by plan.md
Rev 4. Do not rerun pass 1 or pass 2.

```bash
PIN2=04d99a5ea46247effb1777c6f430609f0b223ed3
cd /home/user/cleverly-tmle && git fetch origin main && git checkout $PIN2
uv venv --python 3.13 && uv sync --locked --extra dev && uv pip install psutil
PY=/home/user/cleverly-tmle/.venv/bin/python
cd /home/user/cleverly-beta-plans && git fetch origin main && git checkout -B claude/x160-f2-reruns-3 origin/main
cd external-review/library-audit-2026-12-06
SCRATCH=/tmp/audit-X160-F2c && mkdir -p $SCRATCH
cat > $SCRATCH/run.sh <<'EOS'
for c in R0-rank20-validate R0-rank20-assess R0-rank100-validate R0-rank100-assess; do
  $PY -m harness cell ../../rows/X160/probes/scale/$c.json --out $SCRATCH/$c
done
touch $SCRATCH/DONE
EOS
PY=$PY SCRATCH=$SCRATCH nohup bash $SCRATCH/run.sh > $SCRATCH/run.log 2>&1 &
echo $! > $SCRATCH/pid
```

About 1.5 h in all (10, 12, 25 and 27 min). Keep the session active with foreground
sleep-and-check polling (the same `tools/wait_run.py` call as pass 1, hourly check; never end
the turn mid-run). Checkpoint after each finished cell: copy its `record.json` and `spec.json` to
`rows/X160/probes/scale/records/F2c-<cell>/` on `claude/x160-f2-reruns-3`, commit and push.
After a restart, rerun the same commands; finished cells are skipped. At the end run
`$PY ../../rows/X160/probes/scale/table.py $SCRATCH > ../../rows/X160/probes/scale/records/F2c-table.md`,
commit, push, open a plans PR "X160-F2 rerun cells, pass 3" (if PR creation fails, report the
branch), report once to the X160 thread with each cell's status, `stages.report`,
`stage_peaks.report`, `report_start_rss`, fit wall and `measured`, then delete `$SCRATCH`.

## Pass 2 (done 2026-12-10, plans #1546)

Status: ready. cleverly-tmle #1127 (heap release after each candidate) merged 2026-12-10 as 04d99a5e; PIN2 is filled in
below. Pass 1 (below) is done: its records are in
`rows/X160/probes/scale/records/F2-*` (plans #1535); do not rerun it. Pass 2 reruns three cells,
judged by the restated rows in [plan.md](plan.md) "Rerun cells that confirm the fix" (Rev 3).

```bash
PIN2=04d99a5ea46247effb1777c6f430609f0b223ed3
cd /home/user/cleverly-tmle && git fetch origin main && git checkout $PIN2
uv venv --python 3.13 && uv sync --locked --extra dev && uv pip install psutil
PY=/home/user/cleverly-tmle/.venv/bin/python
cd /home/user/cleverly-beta-plans && git fetch origin main && git checkout -B claude/x160-f2-reruns-2 origin/main
cd external-review/library-audit-2026-12-06
SCRATCH=/tmp/audit-X160-F2b && mkdir -p $SCRATCH
cat > $SCRATCH/run.sh <<'EOS'
for c in R0-rank20-validate R0-rank100-validate R0-rank100-assess; do
  $PY -m harness cell ../../rows/X160/probes/scale/$c.json --out $SCRATCH/$c
done
touch $SCRATCH/DONE
EOS
PY=$PY SCRATCH=$SCRATCH nohup bash $SCRATCH/run.sh > $SCRATCH/run.log 2>&1 &
echo $! > $SCRATCH/pid
```

About 1 h in all (10, 25 and 25 min). Each record now also holds `report_start_rss` and
`measured` (design-build count and the five standalone walls); the route adds a `measure` stage
after the report stage. Keep the session alive and checkpoint exactly as in pass 1 below (same
`tools/wait_run.py` call; the checkpoint copies each finished cell's `record.json` and
`spec.json` to `rows/X160/probes/scale/records/F2b-<cell>/` on `claude/x160-f2-reruns-2`, then
commits and pushes). A restart reruns the same commands; finished cells are skipped. At the end
run `$PY ../../rows/X160/probes/scale/table.py $SCRATCH > ../../rows/X160/probes/scale/records/F2b-table.md`,
commit, push, open a plans PR "X160-F2 rerun cells, pass 2", report to the X160 thread with each
cell's status, `stages.report`, `stage_peaks.report`, `report_start_rss` and `measured`, then
delete `$SCRATCH`.

## Pass 1 (done 2026-12-10, plans #1535)

cleverly-tmle #1114 merged 2026-12-10 as 12dddda8; PIN is filled in below. The cells and their
expected values are the table in [plan.md](plan.md) "Rerun cells that confirm the fix", which
went through review 1.

## What runs

The audit harness (plans `external-review/library-audit-2026-12-06/harness/`, see `HOWTO.md`)
on route `rows/X160/probes/scale/x160_routes.py:rank`, at n = 100,000, p = 100. R0 cells use L0
learners and R1 cells use CatBoost L1. Nine cells, run in this order:

| spec | what it measures | expected wall |
| --- | --- | --- |
| `R0-rank20` | default `keep_fits=True`, 20 candidates (6.57 GB at the pin) | 10 min |
| `R0-rank20-nokeep` | the opt-out, 20 candidates | 10 min |
| `R0-rank20-validate` | `R0-rank20` plus a timed `ranking.validate()` | 10 min |
| `R0-rank100` | default, 100 candidates (out of memory at the pin) | 15 to 20 min |
| `R0-rank100-nokeep` | the opt-out, 100 candidates | 15 min |
| `R0-rank100-validate` | `R0-rank100` plus a timed `ranking.validate()` | 20 min |
| `R0-rank100-assess` | `R0-rank100` plus a timed `ranking.assess(include_refits=False)` | 20 min |
| `R1-rank20` | CatBoost, default, 20 candidates (6.92 GB at the pin) | 1 h |
| `R1-rank100` | CatBoost, default, 100 candidates; informational, may reach its 6 h budget | 5 to 6 h |

About 9 h in all. The R1 specs set `warm_limit_s` to 1,800 s, so a cold fit longer than 30 min
gets no warm repeats.

Scratch: `/tmp/audit-X160-F2` (generated data and outputs; deleted at the end, never committed).

## Setup

```bash
PIN=12dddda843cc2f343f8856e4d75460b2bcd26bf8
cd /home/user/cleverly-tmle && git fetch origin main && git checkout $PIN
uv venv --python 3.13 && uv sync --locked --extra dev && uv pip install catboost psutil
PY=/home/user/cleverly-tmle/.venv/bin/python
cd /home/user/cleverly-beta-plans && git fetch origin main && git checkout -B claude/x160-f2-reruns origin/main
cd external-review/library-audit-2026-12-06
SCRATCH=/tmp/audit-X160-F2 && mkdir -p $SCRATCH
```

## Command (resumable)

```bash
cat > $SCRATCH/run.sh <<'EOF'
for c in R0-rank20 R0-rank20-nokeep R0-rank20-validate R0-rank100 R0-rank100-nokeep \
         R0-rank100-validate R0-rank100-assess R1-rank20 R1-rank100; do
  $PY -m harness cell ../../rows/X160/probes/scale/$c.json --out $SCRATCH/$c
done
touch $SCRATCH/DONE
EOF
PY=$PY SCRATCH=$SCRATCH nohup bash $SCRATCH/run.sh > $SCRATCH/run.log 2>&1 &
echo $! > $SCRATCH/pid
```

A rerun skips every cell whose `record.json` is final, so after any restart run the same
commands again unchanged. A `memory_budget` or `wall_budget` stop is a result: record it, and do
not rerun.

## Keep the session alive, and checkpoints

Cloud machines restart when a session sits idle, which kills background jobs. Keep the turn going
for the whole run and never end it while a cell runs. Check once an hour with
`tools/wait_run.py` (Bash timeout 3,300,000 ms):

```bash
python /home/user/cleverly-beta-plans/tools/wait_run.py --pid $(cat $SCRATCH/pid) \
  --log $SCRATCH/run.log --done-file $SCRATCH/DONE --max-minutes 50 \
  --checkpoint-cmd "bash $SCRATCH/ckpt.sh"
```

where `$SCRATCH/ckpt.sh` copies each finished cell's `record.json` and `spec.json` (not learner
logs or data) to `rows/X160/probes/scale/records/F2-<cell>/` on plans branch
`claude/x160-f2-reruns`, then commits and pushes (`git add -f` if ignored). On `stopped`, read the
log tail, rerun the setup's `cd`s and the same launch commands.

## Results

At the end run

```bash
$PY ../../rows/X160/probes/scale/table.py $SCRATCH > ../../rows/X160/probes/scale/records/F2-table.md
```

Commit and push it, then open a plans PR from `claude/x160-f2-reruns` into main titled "X160-F2
rerun cells". Report to the X160 thread: the table, each cell's status and report-stage wall, and
anything that is not `completed`. Delete `$SCRATCH` at the end.
