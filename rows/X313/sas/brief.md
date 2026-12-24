# Runner brief: `sparse-arm-support`, revision X313

**Ready to start.** Eric accepted the label on 2026-12-24 05:25Z (plan section 9, question 1), and `RUN` is pinned below.

PRIORITY: fix study. Run-only. Do not change code, seeds, thresholds, tests or outputs, and do not rerun to change a result. Report to the X313 row thread, or to the coordinator if that thread is closed, once: when the run is done or blocked.

**What:** one declared run of `tests/studies/sparse_arm_support.py`: 81,600 fits of 12 cells (about 5 core-hours), and the proof that the other 39 cells still give their committed numbers (`carry`, 798 refits, about 4 core-hours). Python only: no R, no
Docker, no Google VM and no local machine.

**Placement:** one Claude Cloud runner with 4 cores, about **3 hours**. One carried cell, `SL_scale`, is a single process of about 2.5 hours that writes nothing before its end, so it starts first.

## Setup

```bash
cat > ~/sas.env <<'ENV'
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export TMLE=/home/user/cleverly-tmle PLANS=/home/user/cleverly-beta-plans   # correct these if the clones are elsewhere
export RUN=23796e78e4bdb5a15ba68644e7d2302bca80bcae
export F18=$HOME/f18-units PUSH=$HOME/sas-push LOG=$HOME/sas.log DONE=$HOME/sas.done
export OUT=$PUSH/rows/X313/sas/out
ENV
source ~/sas.env
cd $TMLE && git fetch origin claude/project-thread-751ciw && git checkout --detach $RUN
uv sync --extra dev          # can take 15 minutes
cd $PLANS && git fetch origin main && git worktree add -B claude/x313-sas-out $PUSH origin/main
mkdir -p $OUT $F18 $HOME/f18-raw
for i in 1 2 3 4; do
  git fetch origin claude/x151-f18-step7-out-$i
  git archive FETCH_HEAD rows/X151/fixes/F18/step7/out/shard-$i/0d99f0708cb2 | tar x -C $HOME/f18-raw
  cp -r $HOME/f18-raw/rows/X151/fixes/F18/step7/out/shard-$i/0d99f0708cb2 $F18/
done
find $F18 -name '*.npz' | wc -l     # 1290
```

Start every later command block with `source ~/sas.env`. Then check, in `$TMLE`:

- `git status --short` is empty and `git rev-parse HEAD` prints `$RUN`;
- `.venv/bin/python -c "import cleverly; print(cleverly.__file__)"` prints a path in `$TMLE/src`;
- `.venv/bin/python -m pytest -q tests/unit/test_sparse_arm_support.py` fails only `test_the_committed_record_fails_only_as_the_stated_exception` and `test_the_readings_the_docs_quote_are_the_records`, which read the old record.

## Run

```bash
source ~/sas.env; cd $TMLE; rm -f $DONE
export REST=$(.venv/bin/python -c "from tests.studies import sparse_arm_support as s; print(','.join(c.name for c in s.CELLS if c.name not in s.RERUN and c.name != 'SL_scale'))")
cat > ~/sas.sh <<'SH'
S=".venv/bin/python -m tests.studies.sparse_arm_support"
$S carry --carried $F18 --output $OUT/carry --jobs 1 --cells SL_scale & a=$!
$S carry --carried $F18 --output $OUT/carry --jobs 1 --cells SL_L0.02_noid & b=$!
$S run --output $OUT/units --jobs 2; r=$?
wait $b; y=$?
$S carry --carried $F18 --output $OUT/carry --jobs 3 --cells $REST; z=$?   # it skips the cells whose file exists
wait $a; x=$?
echo "exit run=$r carry=$x,$y,$z" > $DONE
SH
nohup sh ~/sas.sh > $LOG 2>&1 &
echo $! > ~/sas.pid
```

Stay in the turn until the run ends. Each check is one call with the Bash timeout at `3300000`:

```bash
source ~/sas.env; cd $PLANS
python3 tools/wait_run.py --pid $(cat ~/sas.pid) --log $LOG --done-file $DONE \
  --progress-cmd "find $OUT -name '*.npz' -o -name '*.json' | wc -l" --checkpoint-every 30 --max-minutes 50 \
  --checkpoint-cmd "cd $PUSH && git add -f --sparse rows/X313/sas/out && (git diff --cached --quiet || git commit -qm 'X313 sparse-arm checkpoint') && git push -q -u origin claude/x313-sas-out"
```

If the long timeout is refused, use `--max-minutes 9 --checkpoint-every 9` with timeout `600000`. Commit nothing in `$TMLE`: the run refuses a dirty tree.

## Resume

Set up on the same commit, with `git worktree add -B claude/x313-sas-out $PUSH origin/claude/x313-sas-out` in place of the `origin/main` line. The same command skips every unit and every proof file that exists. Each fit's seed depends on its key alone.

## Finish

1. Read `$DONE` and the end of the log. Every part must say 0.
2. If a line of the proof says `"pass": false`, report it with its `worst_field` and `max_diff`. Do not rerun the cell.
3. Summarize, and push:

```bash
source ~/sas.env; cd $TMLE
.venv/bin/python -m tests.studies.sparse_arm_support summarize --output $OUT/units --carried $F18 --carry $OUT/carry --json $OUT/summary.json > $OUT/report.txt; tail -40 $OUT/report.txt
cp $LOG $OUT/run.log
```

   Then run the checkpoint command once more by hand. The verdict can be FAIL: that is a finished run.
4. Report: the commit pushed, `$DONE`, the wall time, any restart, the `gates` of `summary.json`, and every row of a red gate. State the numbers and no verdict of your own.
5. Delete `~/sas.*`, `~/f18-raw`, `~/f18-units` and the worktree after the push. The branch stays: the record's `provenance.json` cites its units.
