# Runner brief: X313 registered study `clustered-arm-reference`

PRIORITY: fix study. Run-only. Do not change code, seeds, thresholds, tests or outputs, and do not rerun to
change a result. Report to the X313 row thread, or to the coordinator if that thread is closed, once: when the
run is done or blocked.

**What:** one declared run of `tests/canonical/clustered_arm_reference/regenerate.py`: 444,000 kept fits of the shipped
`TMLE` in 9 cells (4,000 of them `DRTMLE`), and 16,000 fits of the primary phase. Python only: no R, no Docker, no
Google VM and no local machine.

**Placement:** one Claude Cloud runner with 4 cores. A fit takes 0.03 to 0.09 CPU-seconds here (`DRTMLE` 0.35), so the run is about 8 CPU-hours: **2 to 3 hours
of wall time on 4 cores**, plus about 30 minutes of setup and pushing. If the rate at the first checkpoint puts the finish more than 50% later,
say so to the row thread and carry on.

## Setup

```bash
cat > ~/x313.env <<'ENV'
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export TMLE=/home/user/cleverly-tmle PLANS=/home/user/cleverly-beta-plans   # correct these if the clones are elsewhere
export CKPT=$HOME/x313-ckpt OUT=$HOME/x313-out LOG=$HOME/x313-run.log DONE=$HOME/x313-run.done
export PACKS=$CKPT/rows/X313/study/checkpoints
ENV
source ~/x313.env
cd $TMLE && git fetch origin claude/project-thread-751ciw
git checkout -B claude/x313-clustered-arm d20c878277e1ba63e0ad3e5d5a8c79d6d9e89f81
git push -u origin claude/x313-clustered-arm
git sparse-checkout list 2>/dev/null   # if it prints folders: git sparse-checkout add 'tests/canonical/clustered_arm_reference/**'
uv sync --extra dev          # can take 15 minutes
cd $PLANS && git fetch origin main && git worktree add -B claude/x313-clustered-arm-ckpt $CKPT origin/main
```

Start every later command block with `source ~/x313.env`. Then check, in `$TMLE`:

- `git status --short` is empty, and `git rev-parse HEAD @{u}` prints the commit above twice;
- `.venv/bin/python -c "import cleverly; print(cleverly.__file__)"` prints a path in `$TMLE/src`;
- `.venv/bin/python -m pytest -q tests/unit/test_clustered_arm_reference_design.py` passes (67 tests);
- `$CKPT/rows/X313/study/ckpt.py` exists (if `$CKPT` is a lean checkout, `git -C $CKPT sparse-checkout add 'rows/X313/**'`).

## Run

```bash
source ~/x313.env; cd $TMLE; rm -f $DONE
nohup sh -c '.venv/bin/python -m tests.canonical.clustered_arm_reference.regenerate --output $OUT --jobs $(nproc --all); echo "exit $?" > $DONE' > $LOG 2>&1 &
echo $! > ~/x313.pid
```

`$OUT` must be empty or absent at every launch, and nothing but the driver writes there. Use `nproc --all`:
plain `nproc` reads the thread variable and answers 1. Stay in the turn until the run ends. Each check is one
call with the Bash timeout at `3300000`:

```bash
source ~/x313.env; cd $PLANS
python3 tools/wait_run.py --pid $(cat ~/x313.pid) --log $LOG --done-file $DONE \
  --progress-cmd "find ~/.cache/cleverly/runs/clustered-arm-reference -name '*.pkl.gz' | wc -l" \
  --checkpoint-every 20 --max-minutes 50 \
  --checkpoint-cmd "python3 $CKPT/rows/X313/study/ckpt.py pack $PACKS && cd $CKPT && git add -f --sparse rows/X313/study/checkpoints && (git diff --cached --quiet || git commit -qm 'X313 clustered-arm checkpoint') && git push -q -u origin claude/x313-clustered-arm-ckpt"
```

If the long timeout is refused, use `--max-minutes 9 --checkpoint-every 10` with timeout `600000`. About 460,000 checkpoint files
are expected (10 to 15 minutes of tables follow the last one, at up to 6 GB of memory, with no change in the count), and all packs together are about 150 MB. Never commit anything in `$TMLE` while the run is
going: the run key hashes the tree.

## Resume

After a stop, set up as above on the same commit. If `~/.cache/cleverly/runs/clustered-arm-reference` is gone,
run `cd $PLANS && git fetch origin claude/x313-clustered-arm-ckpt && git worktree add -B claude/x313-clustered-arm-ckpt $CKPT origin/claude/x313-clustered-arm-ckpt`
(instead of the `origin/main` line of the setup), and then
`python3 $CKPT/rows/X313/study/ckpt.py restore $PACKS`. If `git status --short` in `$TMLE` lists files under
`tests/canonical/clustered_arm_reference/`, move them out of the tree. Empty `$OUT`, run the same command, and check
that the log says it is reusing checkpointed replicates. Every fit's seed depends on its key alone, so a
resumed run gives the same rows.

On the same machine, skip the `git worktree add` line, because `$CKPT` already exists. If the log does not say that it reuses
checkpoints (a different Python version or CPU library can change the run key), stop the run and report it to the row thread.

## Finish

1. Read `$DONE` and the end of the log. **An exit code of 1 with "performance gates failed" or "statistical
   property gates failed" is a finished run**: the driver publishes the record and then reports the red
   verdict. Any other traceback is a failure: relaunch once from the checkpoints, and if it fails again push
   the checkpoints and report the text.
2. The driver has copied its files into `tests/canonical/clustered_arm_reference/`. In `$TMLE`:
   `git add tests/canonical/clustered_arm_reference`, check that `git status --short` lists nothing outside that
   folder, commit as "clustered-arm-reference: declared run" and push to `claude/x313-clustered-arm`. Open no PR: the row
   thread merges the branch.
3. Run the checkpoint command once more by hand, so that the last pack is pushed.
4. Report: the commit, the exit code, the wall time, the restarts, and `gates.csv` with its columns `gate`,
   `cell`, `value`, `ci_lower`, `ci_upper` and `passed`. State the numbers and no verdict of your own.
5. Scratch: `~/x313.env`, `~/x313.pid`, `~/x313-run.log*`, `~/x313-run.done`, `~/x313-out`,
   `~/.cache/cleverly/runs/clustered-arm-reference` and the worktree `~/x313-ckpt` (`git worktree remove`). Delete them
   after both pushes. The checkpoint branch stays until the row's PR merges.

If `git push` fails server-side ("commit_refs"), push the files through the REST git data API
(`guide/environment.md`, "Cloud sessions").
