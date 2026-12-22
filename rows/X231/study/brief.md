# Runner brief: X231 registered study `snmm-near-floor`

PRIORITY: fix study. Run-only. Do not change code, seeds, thresholds, tests or outputs, and do not rerun to
change a result. Report to the X231 row thread, or to the coordinator if that thread is closed, once: when the
run is done or blocked.

**What:** one declared run of `tests/canonical/snmm_near_floor/regenerate.py`: 438,800 kept fits of the
shipped `StructuralNestedMean` in 31 cells, and 8,000 fits of the primary phase. Python only: no R, no
Docker, no Google VM and no local machine.

**Placement:** one Claude Cloud runner with 4 cores. The driver's smoke here took 0.17 CPU-seconds a fit and
the cells' own mix averages about 0.12, so the run is about 16 CPU-hours: **4 hours of wall time on 4 cores**, plus about
30 minutes of setup and pushing. If the rate at the first checkpoint puts the finish more than 50% later,
say so to the row thread and carry on.

## Setup

```bash
cat > ~/x231.env <<'ENV'
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export TMLE=/home/user/cleverly-tmle PLANS=/home/user/cleverly-beta-plans   # correct these if the clones are elsewhere
export CKPT=$HOME/x231-ckpt OUT=$HOME/x231-out LOG=$HOME/x231-run.log DONE=$HOME/x231-run.done
export PACKS=$CKPT/rows/X231/study/checkpoints
ENV
source ~/x231.env
cd $TMLE && git fetch origin claude/project-thread-n14xya
git checkout -B claude/x231-near-floor 2ab5edb87be545c74ff9fe363d3db6f963d802d7
git push -u origin claude/x231-near-floor
uv sync --extra dev          # can take 15 minutes
cd $PLANS && git fetch origin main && git worktree add -B claude/x231-near-floor-ckpt $CKPT origin/main
```

Start every later command block with `source ~/x231.env`. Then check, in `$TMLE`:

- `git status --short` is empty, and `git rev-parse HEAD @{u}` prints the commit above twice;
- `.venv/bin/python -c "import cleverly; print(cleverly.__file__)"` prints a path in `$TMLE/src`;
- `.venv/bin/python -m pytest -q tests/unit/test_snmm_near_floor_design.py` passes (31 tests);
- `$PLANS/rows/X231/study/ckpt.py` exists (from plans `main`).

## Run

```bash
source ~/x231.env; cd $TMLE; rm -f $DONE
nohup sh -c '.venv/bin/python -m tests.canonical.snmm_near_floor.regenerate --output $OUT --jobs $(nproc --all); echo "exit $?" > $DONE' > $LOG 2>&1 &
echo $! > ~/x231.pid
```

`$OUT` must be empty or absent at every launch, and nothing but the driver writes there. Use `nproc --all`:
plain `nproc` reads the thread variable and answers 1. Stay in the turn until the run ends. Each check is one
call with the Bash timeout at `3300000`:

```bash
source ~/x231.env; cd $PLANS
python3 tools/wait_run.py --pid $(cat ~/x231.pid) --log $LOG --done-file $DONE \
  --progress-cmd "find ~/.cache/cleverly/runs/snmm-near-floor -name '*.pkl.gz' | wc -l" \
  --checkpoint-every 45 --max-minutes 50 \
  --checkpoint-cmd "python3 $PLANS/rows/X231/study/ckpt.py pack $PACKS && cd $CKPT && git add -f rows/X231/study/checkpoints && (git diff --cached --quiet || git commit -qm 'X231 near-floor checkpoint') && git push -q -u origin claude/x231-near-floor-ckpt"
```

If the long timeout is refused, use `--max-minutes 9` with timeout `600000`. About 446,800 checkpoint files
are expected, and all packs together are about 85 MB. Never commit anything in `$TMLE` while the run is
going: the run key hashes the tree.

## Resume

After a stop, set up as above on the same commit. If `~/.cache/cleverly/runs/snmm-near-floor` is gone,
check out `claude/x231-near-floor-ckpt` in `$CKPT` (instead of `origin/main`) and run
`python3 $PLANS/rows/X231/study/ckpt.py restore $PACKS`. If `git status --short` in `$TMLE` lists files under
`tests/canonical/snmm_near_floor/`, move them out of the tree. Empty `$OUT`, run the same command, and check
that the log says it is reusing checkpointed replicates. Every fit's seed depends on its key alone, so a
resumed run gives the same rows.

## Finish

1. Read `$DONE` and the end of the log. **An exit code of 1 with "performance gates failed" or "statistical
   property gates failed" is a finished run**: the driver publishes the record and then reports the red
   verdict. Any other traceback is a failure: relaunch once from the checkpoints, and if it fails again push
   the checkpoints and report the text.
2. The driver has copied its files into `tests/canonical/snmm_near_floor/`. In `$TMLE`:
   `git add -f tests/canonical/snmm_near_floor`, check that `git status --short` lists nothing outside that
   folder, commit as "snmm-near-floor: declared run" and push to `claude/x231-near-floor`. Open no PR: the row
   thread merges the branch.
3. Run the checkpoint command once more by hand, so that the last pack is pushed.
4. Report: the commit, the exit code, the wall time, the restarts, and `gates.csv` with its columns `gate`,
   `cell`, `value`, `ci_lower`, `ci_upper` and `passed`. State the numbers and no verdict of your own.
5. Scratch: `~/x231.env`, `~/x231.pid`, `~/x231-run.log*`, `~/x231-run.done`, `~/x231-out`,
   `~/.cache/cleverly/runs/snmm-near-floor` and the worktree `~/x231-ckpt` (`git worktree remove`). Delete them
   after both pushes. The checkpoint branch stays until the row's PR merges.

If `git push` fails server-side ("commit_refs"), push the files through the REST git data API
(`guide/environment.md`, "Cloud sessions").
