# Runner brief: X151 Q3 step 0 replay (run-only, Sonnet medium)

Report to the X151 row thread `cmsg_013CscbJrJhves7imeu355zqK4qysP7NHDfcEpbg2dn886` once, at
the finish or on failure.

- Do not change code, scripts, seeds or the comparison. Do not rerun a key to change its verdict.
- Keep the session active for the whole run. Poll in the foreground with sleep-and-check every
  few minutes, and never end the turn mid-run.
- After a machine restart, relaunch the same command. It resumes from the per-key JSON files.
- Push the JSON verdicts to the plans branch below at least hourly and at the finish.

## Set-up

```bash
S=/tmp/claude-0; mkdir -p $S
RUN=08a5e5acfd881c0c0b6c08a80c859da3f2d8a831
BR=claude/x151-step0-replay                       # plans results branch
git clone -q https://github.com/esbraun/cleverly-tmle $S/ctmle && git -C $S/ctmle checkout -q $RUN
cd $S/ctmle && uv sync --locked --extra dev        # the lock at RUN
git clone -q https://github.com/esbraun/cleverly-beta-plans $S/plans
git -C $S/plans checkout -q -B $BR origin/main
STORE=$S/store; mkdir -p $STORE
for i in $(seq 0 11); do
  git -C $S/plans fetch -q origin claude/x151-regen-property-P$i
  git -C $S/plans archive FETCH_HEAD rows/X151/fixes/regen/property | tar -x -C $STORE
done
ls $STORE/rows/X151/fixes/regen/property/*/done | wc -l   # finished keys; report this number
OUT=$S/plans/rows/X151/fixes/regen/step0/replay; mkdir -p $OUT
```

## Run

Launch as a tracked background task with a timeout of 7,200,000 ms, then relaunch until it
reports `replayed N keys`:

```bash
cd $S/ctmle && OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONPATH=src:. \
  .venv/bin/python $S/plans/rows/X151/fixes/regen/step0/replay.py \
  $STORE/rows/X151/fixes/regen/property $OUT 3 >> $S/step0.log 2>&1
```

- The cost is about 11 core-h, or about 4 h at 3 processes on a 4-core, 16 GB runner.
- Keep 3 processes. The largest key peaks at about 5.2 GB.
- Out of memory: report it. Do not lower the process count.

## Push (hourly and at the finish)

```bash
cd $S/plans && git add rows/X151/fixes/regen/step0/replay && cp $S/step0.log rows/X151/fixes/regen/step0/replay.log && git add rows/X151/fixes/regen/step0/replay.log && git commit -qm "X151 Q3 step 0 replay: <n> keys" && git push -q -u origin $BR
```

## Report

Include:
- the final log line: keys replayed and the differing keys;
- the number of finished keys;
- the wall time;
- the last commit on `$BR`.

Do not interpret the result. The row thread does that.
