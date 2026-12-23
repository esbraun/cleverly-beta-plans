# Runner brief: X231 second excluded pilot (`snmm-near-floor`, 20,000 kept fits per rare cell)

Run-only. Do not change code, seeds, thresholds or outputs, and do not rerun to change a result.
Report to the X231 row thread, or to the coordinator if that thread is closed, when done or blocked.

**What:** `rows/X231/pilot2/near_floor.py` fits the shipped `StructuralNestedMean` on the three rare
laws of plan section 5 until 20,000 fits return in each. Its coverage sets the number of
replications of the registered study. The draws are excluded from that study.

**Placement:** one Claude Cloud runner with 4 cores. The first pilot ran at about 14 fits a second.
`rare0` and `r04b` need about 20,000 attempts each and `rare1` about 51,000, because 61% of
them refuse at a nuisance GLM. That is about 7 CPU-hours, or 2 hours of wall time, plus setup. No R, no
Google VM and no local machine is needed.

## Setup

```bash
git clone --filter=blob:none https://github.com/esbraun/cleverly-tmle && cd cleverly-tmle
git checkout 27ca206ba3f7ecee22fe46bf3535c0487090c3c2   # branch claude/project-thread-6hjp2d
uv sync --extra dev
git clone --filter=blob:none https://github.com/esbraun/cleverly-beta-plans ../plans
cd ../plans && git checkout -B claude/x231-pilot2 origin/main
cat > ~/x231.env <<'ENV'
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export TMLE=$HOME/cleverly-tmle PLANS=$HOME/plans      # the two clones: correct them if they are elsewhere
export OUT=$PLANS/rows/X231/pilot2/rows LOG=$HOME/x231-pilot2.log
ENV
```

Start every later command block with `source ~/x231.env`. Check that
`$TMLE/.venv/bin/python -c "import cleverly; print(cleverly.__file__)"` prints a path in `$TMLE/src`.

## Run

```bash
source ~/x231.env; cd $PLANS/rows/X231/pilot2
nohup sh -c 'for c in rare0 rare1 r04b; do $TMLE/.venv/bin/python near_floor.py $c --keep 20000 --out $OUT --jobs $(nproc --all) || exit 1; done; touch $HOME/x231-pilot2.done' > $LOG 2>&1 &
echo $! > ~/x231.pid
```

Then stay in the turn until it ends. Each check is one call with the Bash timeout at `3300000`:

```bash
source ~/x231.env; cd $PLANS
python tools/wait_run.py --pid $(cat ~/x231.pid) --log $LOG --done-file ~/x231-pilot2.done \
  --progress-cmd "ls $OUT | grep -c 'csv.gz$'" --checkpoint-every 30 --max-minutes 50 \
  --checkpoint-cmd "cd $PLANS && git add -f rows/X231/pilot2/rows/*.csv.gz && (git diff --cached --quiet || git commit -qm 'X231 pilot 2 checkpoint') && git push -q -u origin claude/x231-pilot2"
```

If the long timeout is refused, use `--max-minutes 9` with timeout `600000`. About 46 blocks are
expected.

## Checkpoints and resume

Each block of 2,000 attempts is one `rows/<cell>-NNN.csv.gz`, written whole. After a stop, check out
`claude/x231-pilot2` and run the same command: finished blocks are read, not refitted. Seeds depend
only on the cell and the attempt number, so a resumed run gives the same rows.

If the measured rate would finish more than 50% later than 2 hours, say so in the report and carry on.

## Finish

1. `$TMLE/.venv/bin/python near_floor.py --summary --out $OUT --keep 20000 > summary.txt` in
   `rows/X231/pilot2/`. Push the last blocks and `summary.txt` to `claude/x231-pilot2`. Open no PR: the
   study thread copies `summary.txt` to main and leaves the rows on that branch.
2. Report the `summary.txt` text, the wall time and any error. State the numbers and no verdict.
3. Scratch: `~/x231.env`, `~/x231.pid`, `~/x231-pilot2.log*`, `~/x231-pilot2.done`. Delete them after the push.

On a traceback, rerun the command once. If it fails again, push what is done and report the text.
