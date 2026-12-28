# Runner brief: X343, the study `working-model-few-events` and the rerun of two cells of `projection-thin-cells`, four shards

Draft, 2026-12-28: the marks between `@` signs are filled in when the study is declared. **Do not start while `rows/X343/row.md` has a `hold:` line that says "no launch".**

PRIORITY: fix study

**Runner:** Sonnet 5.6 (`claude-sonnet-5-6`), medium effort, run-only. Do not change code, seeds, thresholds, tests or outputs, and do
not rerun to change a result. Report to the thread "Build working-model fix for event-free rows [X343]" once: when your
shard is done or blocked. Send nothing about checkpoints. Both repos are public: put no credentials, account details or
personal details in a commit or a log.

**What:** shard `I` of 4 of two runs, one after the other, on the same commit.

| run | module | keys in a shard |
| --- | --- | --- |
| `new` | `tests.canonical.working_model_few_events.regenerate` | @NEW@ |
| `rerun` | `tests.canonical.projection_thin_cells.rerun` | 1,000 primary and 55,000 property fits |

Python only: no R, no Docker, no Google VM and no local machine.

**Placement:** four Claude Cloud runners with 4 cores each, one per shard, started together. The pilot's rates give about
@CPU@ CPU-hours in all: **about @WALL@ hours of wall time** a shard, plus 45 minutes of setup and pushing. If the rate puts the
finish more than 50% later, say so to the row thread and carry on.

## Setup

Set `I` to your shard: 1, 2, 3 or 4. Never start a shard that another machine runs.

```bash
cat > ~/x343.env <<'ENV'
export I=1   # your shard: 1, 2, 3 or 4
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONWARNINGS=ignore
export TMLE=/home/user/cleverly-tmle PLANS=/home/user/cleverly-beta-plans   # correct these if the clones are elsewhere
export SHA=@SHA@
export CKPT=$HOME/x343-ckpt BASE=$HOME/x343-s$I BR=claude/x343-few-events-s$I-ckpt
run_env() {   # run_env new, or run_env rerun
  export RUN=$1 OUT=$BASE-$1 LOG=$HOME/x343-$1.log DONE=$HOME/x343-$1.done PID=$HOME/x343-$1.pid
  export PACKS=$CKPT/rows/X343/study/checkpoints-$1-s$I
  case $1 in new) export MODULE=tests.canonical.working_model_few_events.regenerate;;
    rerun) export MODULE=tests.canonical.projection_thin_cells.rerun;; esac
}
ENV
source ~/x343.env
cd $TMLE && git fetch origin claude/project-thread-e1wmkx
git checkout -B claude/x343-few-events-s$I $SHA && git push -u origin claude/x343-few-events-s$I
git sparse-checkout list 2>/dev/null   # if it prints folders: git sparse-checkout add 'tests/canonical/projection_thin_cells/**'
uv sync --locked --extra dev --python /usr/local/bin/python3.13   # the lock's versions; can take 15 minutes
cd $PLANS && git fetch origin main && git worktree add -B $BR $CKPT origin/main
```

If the fetch does not bring the commit, run `git fetch origin $SHA`. Start every later command block with
`source ~/x343.env; run_env new` or `source ~/x343.env; run_env rerun`. Then check, in `$TMLE`:

- `git status --short` is empty, and `git rev-parse HEAD @{u}` prints the commit above twice;
- `.venv/bin/python -c "import cleverly; print(cleverly.__file__)"` prints a path in `$TMLE/src`;
- `.venv/bin/python -m pytest -q tests/unit/test_working_model_few_events_design.py` passes (about 2 minutes), and so does
  `.venv/bin/python -m pytest -q tests/unit/test_projection_thin_cells_design.py -k "rerun or replay or joined or moved or audit"`;
- `$CKPT/rows/X343/study/ckpt.py` exists (if `$CKPT` is a lean checkout, `git -C $CKPT sparse-checkout add 'rows/X343/**'`);
- `df -h ~ && df -i ~` shows at least 10 GB and 500,000 inodes free. The two runs of a shard write about @FILES@ small files.

**Library versions must match.** The merge refuses shards that ran under different versions, and the rerun is compared with a
committed run of these versions. If this line differs from the expected one, stop and report it before you start.

```bash
source ~/x343.env; cd $TMLE; .venv/bin/python -c "
import sys, numpy, scipy, pandas, sklearn; print(sys.version.split()[0], numpy.__version__, scipy.__version__, pandas.__version__, sklearn.__version__)"
```

Expected: `3.13.18 2.5.4 1.18.1 3.1.1 1.9.1` (Python, numpy, scipy, pandas, scikit-learn).

## Run

First `new`. When its log says `complete: True`, do the same with `rerun`. Never run both at once.

```bash
source ~/x343.env; run_env new; cd $TMLE; rm -f $DONE
nohup sh -c '.venv/bin/python -m $MODULE --output $OUT --shard $I/4 --jobs $(nproc --all); echo "exit $?" > $DONE' > $LOG 2>&1 &
echo $! > $PID
```

`$OUT` must be absent or empty at the first launch, and nothing but the driver writes there. Use `nproc --all`: plain
`nproc` reads the thread variable and answers 1. Never end your turn while a run goes: a cloud machine restarts when
its session sits idle, which kills background jobs. Each check is one call with the Bash timeout at `3300000`:

```bash
source ~/x343.env; run_env new; cd $PLANS
python3 tools/wait_run.py --pid $(cat $PID) --log $LOG --done-file $DONE \
  --progress-cmd "find $OUT/checkpoints -name '*.pkl.gz' | wc -l" \
  --checkpoint-every 45 --max-minutes 50 \
  --checkpoint-cmd "python3 -I $CKPT/rows/X343/study/ckpt.py pack $OUT $PACKS && cd $CKPT && git add -f --sparse rows/X343/study/checkpoints-$RUN-s$I && (git diff --cached --quiet || git commit -qm 'X343 $RUN shard $I checkpoint') && git push -q -u origin $BR"
```

If the long timeout is refused, use `--max-minutes 9 --checkpoint-every 9` with timeout `600000`. After a `ckpt-failed` line,
delete a stale `index.lock` of the `$CKPT` worktree (`git -C $CKPT rev-parse --git-path index.lock` prints it) and run the
checkpoint command by hand. Never change or commit anything in `$TMLE` while a run goes: the run key hashes the tree.

## Resume

A shard resumes from its own `$OUT`: run the same command again on the same commit, without emptying `$OUT`. On a new
machine, set up as above, but take the checkpoint branch (`cd $PLANS && git fetch origin $BR && git worktree add -B $BR $CKPT FETCH_HEAD`
in place of the `origin/main` line), and for each run that has packs do
`mkdir -p $OUT && python3 -I $CKPT/rows/X343/study/ckpt.py restore $OUT $PACKS` before the same command. If the driver refuses
`$OUT` because of another resume key, a library version or the commit differs: fix that. Never pass `--fresh`. A fit's seed
depends on its key alone, so a resumed shard gives the same fits.

## Finish

Do these steps for each of the two runs.

1. Read `$DONE`. The end of the log must say `complete: True` with exit 0. For a traceback, relaunch once. If it fails
   again, push the checkpoints and report the text. A shard gives no verdict, and none is to be computed.
2. Run the checkpoint command once more by hand, so that the last pack and the final `shard.json` are pushed. Then check
   the packs: `python3 -I $CKPT/rows/X343/study/ckpt.py restore ~/x343-verify-$RUN $PACKS`. Then
   `find ~/x343-verify-$RUN -name '*.pkl.gz' | wc -l` must print the `keys` value of `$OUT/shard.json`, and
   `~/x343-verify-$RUN/shard.json` must say `"complete": true`.

Then, once:

3. Report: the checkpoint branch and its commit, both exit codes, the wall times, the restarts, the library versions and
   the numbers of checkpoints. Open no PR.
4. Scratch: `~/x343.env`, the `~/x343-*.pid`, `.log` and `.done` files, `~/x343-s$I-new`, `~/x343-s$I-rerun`, the two
   `~/x343-verify-*` folders and the worktree `~/x343-ckpt` (`git worktree remove`). Delete them after the push and the
   check. The checkpoint branches stay until the row's PR merges.

If `git push` fails server-side ("commit_refs"), push the files through the REST git data API
(`guide/environment.md`, "Cloud sessions").

## The merge (row thread, not the runners)

The row thread restores the four shards of each run and runs `--merge` at the same commit and library versions. The merge of
`new` fits nothing. That of `rerun` fits again up to 4,000 moved property fits and every moved primary fit with the rule off,
195 witnesses, and draws 170,000 samples again for the audit: about one hour on 4 cores, 8 GB of memory and 10 GB of disk.
