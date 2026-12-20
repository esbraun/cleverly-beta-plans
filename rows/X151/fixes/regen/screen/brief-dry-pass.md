# Runner brief: consolidated re-run, step 2 dry pass (replay at D)

Placement: Claude Cloud, two run-only runners (Sonnet 5.5 medium), shards 1/2 and 2/2.

Rate: unmeasured for the full registry. The smoke took 1-90 s per study at K = 2 with 4 jobs, and
refuter-calibration-point's property stream took 465 s at K = 1. The expected time to a pushed
result is 3-8 hours per shard. The per-study wall limit is 30 min, so the worst case is bounded.

Plan: `plan.md` section 4 (this folder). This is a run-only job:

- do not change code, the tool, seeds, K or the study list;
- do not rerun to change a result.

Report once, at finish or failure, to the thread "Plan one consolidated study re-run".

## What it does

It replays replicates 0 and 1 of every registered study not in `MUST` at D, cleverly-tmle main
`e42b72ba`. It then compares each replay with the committed records. The outputs show:

- which studies are not replayable;
- which records are already stale at D;
- how long each study takes.

## Setup (once per runner)

```bash
cat > ~/screen.env <<'EOF'
export SHARD=1/2            # runner 2 writes 2/2
export TAG=1                # runner 2 writes 2
export D=e42b72ba6b8aea7dde178f4c02ab8eb85654a62e
export TOOL_COMMIT=<plans commit of this brief, from the PR merge>
export T=/home/user/cleverly-tmle
export PL=/home/user/cleverly-beta-plans
export OUT=/home/user/screen-dry-$TAG
export LOG=/home/user/screen-dry-$TAG.log
export DONE=/home/user/screen-dry-$TAG.done
export BR=claude/x151-screen-dry-out-$TAG
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
EOF
source ~/screen.env
cd $T && git fetch origin && git checkout --detach $D && git status -s   # must print nothing
uv sync --frozen --extra dev
cd $PL && git fetch origin && git checkout --detach $TOOL_COMMIT
cp $PL/rows/X151/fixes/regen/screen/screen_replay.py /home/user/screen_replay.py
git -C $PL worktree add -B $BR /home/user/plans-out origin/main      # push worktree
```

`Scratch:` `$OUT`, `$LOG`, `$DONE`, `/home/user/screen_replay.py`, `/home/user/plans-out`.

## Launch (and relaunch after any stop: the same command skips finished studies)

```bash
source ~/screen.env; cd $T
nohup sh -c "PYTHONPATH=src:. .venv/bin/python /home/user/screen_replay.py run --out $OUT \
  --replicates 2 --jobs $(nproc --all) --shard $SHARD --limit 1800 && \
  PYTHONPATH=src:. .venv/bin/python /home/user/screen_replay.py committed $OUT > $OUT.committed.txt && \
  touch $DONE" > $LOG 2>&1 &
echo $! > ~/screen.pid
```

`$OUT` must be on the same commit and settings, or `run` refuses it. If it refuses after a
restart, report that and stop. Do not delete `$OUT`.

## Checkpoint push (also the final push)

```bash
cat > ~/push.sh <<'EOF'
source ~/screen.env
D2=/home/user/plans-out/rows/X151/fixes/regen/screen/dry/$TAG
mkdir -p $D2 && rsync -a --delete $OUT/ $D2/out/ && cp $LOG $D2/run.log
[ -f $OUT.committed.txt ] && cp $OUT.committed.txt $D2/
cd /home/user/plans-out && git add -f rows/X151/fixes/regen/screen/dry/$TAG
git commit -qm "X151 screen dry pass shard $TAG checkpoint" && git push -q -u origin $BR || true
EOF
chmod +x ~/push.sh
```

## Keepalive (repeat until `$DONE` exists; never end the turn mid-run)

```bash
source ~/screen.env
python $PL/tools/wait_run.py --pid $(cat ~/screen.pid) --log $LOG --done-file $DONE \
  --progress-cmd "ls $OUT | wc -l" --checkpoint-cmd "bash ~/push.sh" \
  --checkpoint-every 40 --max-minutes 50
```

Run it with the Bash timeout at `3300000`. If that timeout is refused, use `--max-minutes 9` with
`600000` and say so in the report. After a machine restart, re-source the env file. Restore `$OUT`
from the branch first if it is gone:
`rsync -a /home/user/plans-out/rows/X151/fixes/regen/screen/dry/$TAG/out/ $OUT/`.
Then relaunch.

If `git push` fails server-side, push through the REST git data API (plans `guide/environment.md`).

## Finish

Run `bash ~/push.sh` once more and check that the branch holds `out/classified.json`.

Report to the thread:

- the branch and commit;
- the `{'unchanged': .., 'rerun': ..}` line (studies of the other shard count as "absent" there; the row thread combines the shards);
- the count of studies whose status shows "raised", "timeout or crash" or "not replayable".

Then delete every `Scratch:` path except the push worktree's branch.
