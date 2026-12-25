# Runner brief: X336 study `replicate-thin-projections`, four shards

Rev 1, 2026-12-25.

PRIORITY: fix study

**Runner:** Sonnet 5.6 (`claude-sonnet-5-6`), medium effort, run-only. Do not change code, seeds, thresholds, tests or outputs, and do not rerun
to change a result. Report to the thread "Build few-row fix for empty arms [X336]" once: when your shard is done or
blocked. Send nothing about checkpoints. Both repos are public: put no credentials, account details or personal
details in a commit or a log.

**What:** one shard, `I` of 4, of `tests/canonical/replicate_thin_projections/regenerate.py`. Each shard holds a quarter of every cell:
3,000 primary fits and 176,000 property fits. Python only: no R, no Docker, no Google VM and no local machine.

**Placement:** four Claude Cloud runners with 4 cores each, one per shard, started together. The sizing pilot's rates give
about 41 CPU-hours in all, so 10 to 11 a shard: **about 3 hours of wall time**, plus 45 minutes of setup and pushing. If
the rate puts the finish past 6 hours, say so to the row thread and carry on. The rate is not even: the last 1,000 property
fits (`jack_msm` and `refit_msm`) take about 3 seconds each, against 0.1 to 0.7 for the others.

## Setup

Set `I` to your shard: 1, 2, 3 or 4. Never start a shard that another machine runs.

```bash
cat > ~/x336.env <<'ENV'
export I=1   # your shard: 1, 2, 3 or 4
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONWARNINGS=ignore
export TMLE=/home/user/cleverly-tmle PLANS=/home/user/cleverly-beta-plans   # correct these if the clones are elsewhere
export SHA=89fd4bbcc6d848a1890e859511153a81bf3cfc33
export CKPT=$HOME/x336-ckpt OUT=$HOME/x336-s$I LOG=$HOME/x336-run.log DONE=$HOME/x336-run.done
export BR=claude/x336-replicate-thin-s$I-ckpt PACKS=$CKPT/rows/X336/study/checkpoints-s$I
ENV
source ~/x336.env
cd $TMLE && git fetch origin claude/project-thread-i9wihp
git checkout -B claude/x336-replicate-thin-s$I $SHA && git push -u origin claude/x336-replicate-thin-s$I
git sparse-checkout list 2>/dev/null   # if it prints folders: git sparse-checkout add 'tests/canonical/replicate_thin_projections/**'
uv sync --locked --extra dev --python /usr/local/bin/python3.13   # the lock's versions; can take 15 minutes
cd $PLANS && git fetch origin main && git worktree add -B $BR $CKPT origin/main
```

If the fetch does not bring the commit, run `git fetch origin $SHA`. Start every later command block with `source ~/x336.env`. Then check, in `$TMLE`:

- `git status --short` is empty, and `git rev-parse HEAD @{u}` prints the commit above twice;
- `.venv/bin/python -c "import cleverly; print(cleverly.__file__)"` prints a path in `$TMLE/src`;
- `.venv/bin/python -m pytest -q tests/unit/test_replicate_thin_projections_design.py` passes (46 tests, about 2 minutes);
- `$CKPT/rows/X336/study/ckpt.py` exists (if `$CKPT` is a lean checkout, `git -C $CKPT sparse-checkout add 'rows/X336/**'`);
- `df -h ~ && df -i ~` shows at least 10 GB and 400,000 inodes free. A shard writes about 180,000 small files.

**Library versions must match.** The merge refuses shards that ran under different versions. If this line differs from the
expected one, stop and report it to the row thread before you start the run.

```bash
source ~/x336.env; cd $TMLE; .venv/bin/python -c "
import sys, numpy, scipy, pandas, sklearn; print(sys.version.split()[0], numpy.__version__, scipy.__version__, pandas.__version__, sklearn.__version__)"
```

Expected: `3.13.18 2.5.4 1.18.1 3.1.1 1.9.1` (Python, numpy, scipy, pandas, scikit-learn).

## Run

```bash
source ~/x336.env; cd $TMLE; rm -f $DONE
nohup sh -c '.venv/bin/python -m tests.canonical.replicate_thin_projections.regenerate --output $OUT --shard $I/4 --jobs $(nproc --all); echo "exit $?" > $DONE' > $LOG 2>&1 &
echo $! > ~/x336.pid
```

`$OUT` must be absent or empty at the first launch, and nothing but the driver writes there. Use `nproc --all`: plain
`nproc` reads the thread variable and answers 1. Never end your turn while the run goes: a cloud machine restarts when
its session sits idle, which kills background jobs. Each check is one call with the Bash timeout at `3300000`:

```bash
source ~/x336.env; cd $PLANS
python3 tools/wait_run.py --pid $(cat ~/x336.pid) --log $LOG --done-file $DONE \
  --progress-cmd "find $OUT/checkpoints -name '*.pkl.gz' | wc -l" \
  --checkpoint-every 45 --max-minutes 50 \
  --checkpoint-cmd "python3 -I $CKPT/rows/X336/study/ckpt.py pack $OUT $PACKS && cd $CKPT && git add -f --sparse rows/X336/study/checkpoints-s$I && (git diff --cached --quiet || git commit -qm 'X336 shard $I checkpoint') && git push -q -u origin $BR"
```

If the long timeout is refused, use `--max-minutes 9 --checkpoint-every 9` with timeout `600000`. After a `ckpt-failed` line,
delete a stale `index.lock` of the `$CKPT` worktree (`git -C $CKPT rev-parse --git-path index.lock` prints it) and run the
checkpoint command by hand. Expect 179,000 checkpoint files at the end. Never change or commit anything in `$TMLE` while
the run goes: the run key hashes the tree.

## Resume

A shard resumes from its own `$OUT`: run the same command again on the same commit, without emptying `$OUT`. On a new
machine, set up as above, but take the checkpoint branch (`cd $PLANS && git fetch origin $BR && git worktree add -B $BR $CKPT FETCH_HEAD`
in place of the `origin/main` line), and run `mkdir -p $OUT && python3 -I $CKPT/rows/X336/study/ckpt.py restore $OUT $PACKS`
before the same command. If the driver refuses `$OUT` because of another resume key, a library version or the commit
differs: fix that. Never pass `--fresh`. A fit's seed depends on its key alone, so a resumed shard gives the same fits.

## Finish

1. Read `$DONE`. The end of the log must say `complete: True` with exit 0. For a traceback, relaunch once. If it fails
   again, push the checkpoints and report the text. A shard gives no verdict, and none is to be computed.
2. Run the checkpoint command once more by hand, so that the last pack and the final `shard.json` are pushed. Then check
   the packs: `python3 -I $CKPT/rows/X336/study/ckpt.py restore ~/x336-verify $PACKS`. Then
   `find ~/x336-verify -name '*.pkl.gz' | wc -l` must print the `keys` value of `$OUT/shard.json`, and
   `~/x336-verify/shard.json` must say `"complete": true`.
3. Report: the checkpoint branch and its commit, the exit code, the wall time, the restarts, the library versions and the
   number of checkpoints. Open no PR.
4. Scratch: `~/x336.env`, `~/x336.pid`, `~/x336-run.log`, `~/x336-run.done`, `$OUT`, `~/x336-verify` and the worktree
   `~/x336-ckpt` (`git worktree remove`). Delete them after the push and the check. The checkpoint branches stay until the row's
   PR merges.

If `git push` fails server-side ("commit_refs"), push the files through the REST git data API
(`guide/environment.md`, "Cloud sessions").

## The merge (row thread, not the runners)

The row thread restores the four shards and runs `--merge` at the same commit and library versions. It fits nothing. It needs
about 4 GB of memory and 10 GB of disk, and Python 3.13.18 (`/usr/local/bin/python3.13`).
