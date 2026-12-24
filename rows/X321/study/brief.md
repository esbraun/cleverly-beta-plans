# Runner brief: X321 study `ovb-limit-default-level`, two shards

PRIORITY: fix study. Run-only. Do not change code, seeds, thresholds, tests or outputs, and do not rerun to change a
result. Report to the X321 row thread, or to the coordinator if that thread is closed, once: when your shard is done or
blocked.

**What:** one shard, `I` of 2, of `tests/canonical/ovb_limit_default_level/regenerate.py`. The run has 240,000 property
draws (20,000 in each of 12 cells) and 44,000 primary draws. Each shard holds half the property draws; shard 2 also holds the primary
draws. Python only: no R, no Docker, no Google VM and no local machine.

**Placement:** two Claude Cloud runners with 4 cores each, one per shard, started together. A trial run gives **about 4.5 hours of wall
time for shard 1 and 5.5 hours for shard 2** (17 and 21 CPU-hours), plus 30 minutes of setup and pushing. If the rate at the
first checkpoint puts the finish more than 50% later, say so to the row thread and carry on.

## Setup

Set `I` to your shard, 1 or 2.

```bash
cat > ~/x321.env <<'ENV'
export I=1   # your shard: 1 or 2
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONWARNINGS=ignore   # the fits print two known warnings per draw
export TMLE=/home/user/cleverly-tmle PLANS=/home/user/cleverly-beta-plans   # correct these if the clones are elsewhere
export SHA=3c19a0c6840acda0aae25dc5499cfbdcece03092
export CKPT=$HOME/x321-ckpt OUT=$HOME/x321-s$I LOG=$HOME/x321-run.log DONE=$HOME/x321-run.done
export BR=claude/x321-default-level-s$I-ckpt PACKS=$CKPT/rows/X321/study/checkpoints-s$I
ENV
source ~/x321.env
cd $TMLE && git fetch origin claude/project-thread-h6frex
git checkout -B claude/x321-default-level-s$I $SHA && git push -u origin claude/x321-default-level-s$I
git sparse-checkout list 2>/dev/null   # if it prints folders: git sparse-checkout add 'tests/canonical/ovb_limit_default_level/**' 'tests/canonical/ovb_limit_coverage/**' 'tests/canonical/learned_rule_ovb_limits/**'
uv sync --locked --extra dev --python /usr/local/bin/python3.13   # the lock's versions; can take 15 minutes
cd $PLANS && git fetch origin main && git worktree add -B $BR $CKPT origin/main
```

Start every later command block with `source ~/x321.env`. Then check, in `$TMLE`:

- `git status --short` is empty, and `git rev-parse HEAD @{u}` prints the commit above twice;
- `.venv/bin/python -c "import cleverly; print(cleverly.__file__)"` prints a path in `$TMLE/src`;
- `.venv/bin/python -m pytest -q tests/unit/test_ovb_limit_default_level_design.py` passes (31 tests, 2 minutes);
- `$CKPT/rows/X321/study/ckpt.py` exists (if `$CKPT` is a lean checkout, `git -C $CKPT sparse-checkout add 'rows/X321/**'`).

**Library versions must match.** The merge refuses shards that ran under different versions. If the line this prints differs from the expected
one, stop and report it to the row thread before you start the run.

```bash
source ~/x321.env; cd $TMLE; .venv/bin/python -c "
import sys, numpy, scipy, pandas, sklearn; print(sys.version.split()[0], numpy.__version__, scipy.__version__, pandas.__version__, sklearn.__version__)"
```

Expected: `3.13.18 2.5.4 1.18.1 3.1.1 1.9.1` (Python, numpy, scipy, pandas, scikit-learn).

## Run

```bash
source ~/x321.env; cd $TMLE; rm -f $DONE
nohup sh -c '.venv/bin/python -m tests.canonical.ovb_limit_default_level.regenerate --output $OUT --shard $I/2 --jobs $(nproc --all); echo "exit $?" > $DONE' > $LOG 2>&1 &
echo $! > ~/x321.pid
```

`$OUT` must be absent or empty at the first launch, and nothing but the driver writes there. Use `nproc --all`: plain
`nproc` reads the thread variable and answers 1. Stay in the turn until the run ends. Each check is one call with the Bash
timeout at `3300000`:

```bash
source ~/x321.env; cd $PLANS
python3 tools/wait_run.py --pid $(cat ~/x321.pid) --log $LOG --done-file $DONE \
  --progress-cmd "find $OUT/checkpoints -name '*.pkl.gz' | wc -l" \
  --checkpoint-every 20 --max-minutes 50 \
  --checkpoint-cmd "python3 -I $CKPT/rows/X321/study/ckpt.py pack $OUT $PACKS && cd $CKPT && git add -f --sparse rows/X321/study/checkpoints-s$I && (git diff --cached --quiet || git commit -qm 'X321 shard $I checkpoint') && git push -q -u origin $BR"
```

If the long timeout is refused, use `--max-minutes 9 --checkpoint-every 9` with timeout `600000`. After a `ckpt-failed` line,
delete a stale `index.lock` of the `$CKPT` worktree (`git -C $CKPT rev-parse --git-path index.lock` prints it) and run the checkpoint command by hand. Expect 120,000 checkpoint
files in shard 1 and 164,000 in shard 2. Never commit anything in `$TMLE` while the run is going: the run key hashes the
tree.

## Resume

A shard resumes from its own `$OUT`: run the same command again on the same commit, without emptying `$OUT`, and check that the
log says it reuses checkpointed replicates. On a new machine, set up as above, but take the checkpoint branch
(`cd $PLANS && git fetch origin $BR && git worktree add -B $BR $CKPT origin/$BR` in place of the `origin/main` line), and run
`mkdir -p $OUT && python3 -I $CKPT/rows/X321/study/ckpt.py restore $OUT $PACKS` before the same command. If the driver refuses
`$OUT` because of another resume key, a library version or the commit differs: fix that. Never pass `--fresh`. Every fit's seed
depends on its key alone, so a resumed shard gives the same draws.

## Finish

1. Read `$DONE`. The end of the log must say `complete: True` with exit 0. For a traceback, relaunch once; if it fails
   again, push the checkpoints and report the text. A shard gives no verdict, and none is to be computed.
2. Run the checkpoint command once more by hand, so that the last pack and the final `shard.json` are pushed. Then check
   the packs: `python3 -I $CKPT/rows/X321/study/ckpt.py restore ~/x321-verify $PACKS`, and
   `find ~/x321-verify -name '*.pkl.gz' | wc -l` must print the `keys` value of `$OUT/shard.json`, and
   `~/x321-verify/shard.json` must say `"complete": true`.
3. Report: the checkpoint branch and its commit, the exit code, the wall time, the restarts, the library versions and the number
   of checkpoints. The row thread restores both shards, merges them at the run's commit and reads the gates. Open no PR.
4. Scratch: `~/x321.env`, `~/x321.pid`, `~/x321-run.log`, `~/x321-run.done`, `$OUT`, `~/x321-verify` and the worktree `~/x321-ckpt`
   (`git worktree remove`). Delete them after the push and the check. The checkpoint branches stay until the row's PR merges.

If `git push` fails server-side ("commit_refs"), push the files through the REST git data API
(`guide/environment.md`, "Cloud sessions").
