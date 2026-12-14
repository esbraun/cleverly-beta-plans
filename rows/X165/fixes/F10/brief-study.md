# X165-F10 runner brief: SNMM cell-floor study (tune, pilot, primary)

Run-only, Sonnet medium. Do not change code, thresholds, seeds, tests or artifacts, and do not
rerun a finished stage to change its result. Report to the X165 thread ("Deliver audit row X165").
Declaration: plan [rev 5](plan.md) ("What changed from rev 4" wins) and
`tests/studies/snmm_cell_floor.py` on cleverly-tmle branch `claude/x165-f10`.

PIN: cleverly-tmle commit `561b3cd6` (branch `claude/x165-f10`). Machine: cloud, 4 cores.
Scratch: `/tmp/x165-f10-run` and the worktree `/home/user/x165-ckpt` (delete both at the end).

## Setup

```bash
cd /home/user/cleverly-tmle && git fetch origin claude/x165-f10 && git checkout --detach 561b3cd6
uv venv --python 3.13 && uv sync --locked --extra dev
PY=/home/user/cleverly-tmle/.venv/bin/python
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
  VECLIB_MAXIMUM_THREADS=1 PYTHONPATH=src:.
OUT=/tmp/x165-f10-run && mkdir -p $OUT
git worktree add /home/user/x165-ckpt origin/claude/x165-f10 -B x165-f10-results
git status --short   # must print nothing: a declared run refuses a dirty tree
```

## Commands (each resumable: rerun the same command unchanged after any restart)

```bash
nohup $PY -m tests.studies.snmm_cell_floor_run tune --output $OUT/tune --jobs $(nproc --all) \
  > $OUT/tune.log 2>&1 &
# after tune finishes:
nohup $PY -m tests.studies.snmm_cell_floor_run pilot --tuning $OUT/tune/tuning.csv \
  --output $OUT/pilot --jobs $(nproc --all) > $OUT/pilot.log 2>&1 &
# after pilot finishes, and only if the gate below allows it:
nohup $PY -m tests.studies.snmm_cell_floor_run primary --tuning $OUT/tune/tuning.csv \
  --sizing $OUT/pilot/sizing.json --output $OUT/primary --jobs $(nproc --all) \
  > $OUT/primary.log 2>&1 &
```

Expected: tune about 0.3 CPU-h, pilot about 7 (with any extension), primary about 50 CPU-h at
R = 2,800, 71 at 4,000, 92 at 5,200, plus boundary screen about 4 per band and top-ups.

**Gate after the pilot.** Read `$OUT/pilot/sizing.json`. Commit and push the pilot (below), then:
- `rule` is `review`, or `replicates` is null: stop, report the sizing to the X165 thread, and wait.
- `replicates` above 5,200: stop and report (the primary would pass 24 h on 4 cores); the X165
  thread decides on sharding or a local run.
- otherwise start the primary.

**Primary end.** The primary writes `decision.json`. If it stops with an unresolved cell or a
plan-to-review message, that is a result: commit it and report, do not rerun.

## Keep the session alive

Cloud machines restart when a session sits idle, which kills background jobs. Start each command
in the background, then keep the turn going: call

```bash
python /home/user/cleverly-beta-plans/tools/wait_run.py --pid PID --log $OUT/STAGE.log \
  --checkpoint-cmd "$CKPT" --checkpoint-every 60 --max-minutes 50
```

with the Bash tool's timeout at 3300000, and call it again while it prints `running`. Never end the
turn while a stage runs. After a restart or `stopped`, rerun the setup (skip the worktree add if it
exists) and the same stage command; present chunks are never refitted.

## Checkpoints and results

Results go to cleverly-tmle `tests/canonical/snmm_cell_floor/` on branch `claude/x165-f10`, pushed
from the second worktree, never from the run checkout:

```bash
CKPT='D=/home/user/x165-ckpt/tests/canonical/snmm_cell_floor && mkdir -p $D \
  && cp -a /tmp/x165-f10-run/. $D/ && find $D \( -name "*.log" -o -name "*.partial" \) -delete \
  && cd /home/user/x165-ckpt && git add -f tests/canonical/snmm_cell_floor \
  && (git diff --cached --quiet || git commit -qm "SNMM cell-floor study checkpoint") \
  && git push -q origin HEAD:claude/x165-f10'
```

Run it hourly (wait_run does) and at the end of each stage. Commit every file a stage writes
(chunks included; `git add -f` because of `*.gz` ignores). End commit messages with the
attribution lines your session gives. If a single file passes 90 MB, stop and report. If `git push`
fails server-side ("commit_refs"), push through the REST git data API (plans
`guide/environment.md`). Do not open a PR: the X165 thread opens the tmle PR after reading.

## Report (once, at the finish or at a gate stop or failure)

To the X165 thread: the commit with the results, `sizing.json`'s `rule`, `replicates` and expected
top-ups, the primary's `decision.json` (chosen K and each band's pass / fail / unresolved), and
anything that refused or stopped. Then delete `/tmp/x165-f10-run`, remove the worktree
`/home/user/x165-ckpt`, and the local branch `x165-f10-results`.
