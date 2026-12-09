# X160-F2 runner brief: rerun cells that confirm the keep_fits fix

Run-only. Do not change code, specs, thresholds, seeds or the routes, and do not rerun a finished
cell to change its number. Report once, at the end or on a failure you cannot recover from, to
the thread "Work through unclaimed audit rows" (X160).

Status: waits for cleverly-tmle #1114 to merge. The X160 thread fills in PIN below and then asks
the coordinator for a runner. The cells and their expected values are the table in
[plan.md](plan.md) "Rerun cells that confirm the fix", which went through review 1.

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
PIN=<filled in by the X160 thread: the #1114 squash commit on cleverly-tmle main>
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
