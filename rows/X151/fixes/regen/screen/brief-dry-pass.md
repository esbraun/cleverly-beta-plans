# Runner brief: consolidated re-run, step 2 dry pass (replay at D)

Placement: Claude Cloud, two run-only runners (Sonnet 5.5 medium), shards 1/2 and 2/2.

Rate: not measured for the full registry. In the smoke, a study took 1-90 s at K = 2 with 4 jobs,
and refuter-calibration-point's property stream took 465 s at K = 1. Expected time to a pushed
result: 3-8 hours per shard. Each study has a 30-minute wall limit, so the worst case is bounded.

Plan: `plan.md` section 4 (this folder).

Run-only job:

- Do not change code, the tool, seeds, K or the study list.
- Do not rerun to change a result.
- Report once, at finish or failure, to the thread "Plan one consolidated study re-run".

## What it does

The runner replays replicates 0 and 1 of every registered study that is not in `MUST`, at D
(cleverly-tmle main `e42b72ba`). It then compares each replay with the committed records.

The outputs show:

- which studies are not replayable;
- which records are already stale at D;
- how long each study takes.

## Setup

Run this once per runner. After a container rebuild, run it again, then go to Restart.

```bash
cat > ~/screen.env <<'ENVFILE'
export SHARD=1/2            # runner 2 writes 2/2
export TAG=1                # runner 2 writes 2
export D=e42b72ba6b8aea7dde178f4c02ab8eb85654a62e
export TOOL_SHA256=3d683f856ca4b115f354855dc4e34d5dedbdeda400fcc5cb160bc07cd1b981fd
export T=/home/user/cleverly-tmle
export PL=/home/user/cleverly-beta-plans
export OUT=/home/user/screen-dry-$TAG
export LOG=/home/user/screen-dry-$TAG.log
export DONE=/home/user/screen-dry-$TAG.done
export BR=claude/x151-screen-dry-out-$TAG
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
ENVFILE
source ~/screen.env
cd $T && git fetch origin && git checkout --detach $D
uv sync --frozen --extra dev
git status -s                                   # must print nothing; if not, report and stop
cd $PL && git fetch origin && git checkout --detach origin/main
cp $PL/rows/X151/fixes/regen/screen/screen_replay.py /home/user/screen_replay.py
echo "$TOOL_SHA256  /home/user/screen_replay.py" | sha256sum -c -   # must print OK; if not, report and stop
if git ls-remote --exit-code origin $BR >/dev/null; then
  git fetch origin $BR && git worktree add -B $BR /home/user/plans-out origin/$BR
else
  git worktree add -B $BR /home/user/plans-out origin/main
fi
```

`Scratch:` `$OUT`, `$OUT.committed.txt`, `$LOG`, `$DONE`, `/home/user/screen_replay.py`,
`~/screen.env`, `~/push.sh`, `~/screen.pid`, the worktree `/home/user/plans-out`.

## Launch

```bash
source ~/screen.env; cd $T
J=$(python3 -c "import json;print(json.load(open('$OUT/meta.json'))['jobs'])" 2>/dev/null || nproc --all)
nohup sh -c "PYTHONPATH=src:. .venv/bin/python /home/user/screen_replay.py run --out $OUT \
  --replicates 2 --jobs $J --shard $SHARD --limit 1800 && \
  PYTHONPATH=src:. .venv/bin/python /home/user/screen_replay.py committed $OUT > $OUT.committed.txt && \
  touch $DONE" > $LOG 2>&1 &
echo $! > ~/screen.pid
```

The same command relaunches after any stop:

- It skips finished studies, the ones that have a `status.json`.
- It reads the job count from `$OUT/meta.json`, so a resume passes the check on a machine with a
  different core count.

If `run` still refuses `$OUT` (another commit or setting), report that and stop. Do not delete
`$OUT`.

## Restart (machine restart or container rebuild)

1. If the container was rebuilt, re-run Setup. It re-attaches the worktree to `origin/$BR`.
2. If `$OUT` is gone, restore it from the branch:
   `mkdir -p $OUT && cp -a /home/user/plans-out/rows/X151/fixes/regen/screen/dry/$TAG/out/. $OUT/`
3. Launch again.

## Checkpoint push (also the final push)

```bash
cat > ~/push.sh <<'PUSHFILE'
source ~/screen.env
D2=/home/user/plans-out/rows/X151/fixes/regen/screen/dry/$TAG
mkdir -p $D2 && rm -rf $D2/out && cp -a $OUT $D2/out && cp $LOG $D2/run.log
[ -f $OUT.committed.txt ] && cp $OUT.committed.txt $D2/
cd /home/user/plans-out && git add -f rows/X151/fixes/regen/screen/dry/$TAG
git commit -qm "X151 screen dry pass shard $TAG checkpoint" || true
git push -u origin $BR
PUSHFILE
chmod +x ~/push.sh
```

This screen pushes to the single branch `$BR` and opens no PR. The row thread reads the branch.

A failed push shows in the keepalive line. Retry it with `bash ~/push.sh`. If `git push` fails
server-side, push through the REST git data API (plans `guide/environment.md`).

## Keepalive

Repeat this until `$DONE` exists. Never end the turn mid-run.

```bash
source ~/screen.env
python $PL/tools/wait_run.py --pid $(cat ~/screen.pid) --log $LOG --done-file $DONE \
  --progress-cmd "ls $OUT | wc -l" --checkpoint-cmd "bash ~/push.sh" \
  --checkpoint-every 40 --max-minutes 50
```

Run it with the Bash timeout at `3300000`. If that timeout is refused, use `--max-minutes 9` with
`600000` instead, and say so in the report.

## Finish

1. Run `bash ~/push.sh` once more, and check that the branch holds `out/classified.json`.
2. Report to the thread:
   - the branch and commit;
   - the `{'unchanged': .., 'rerun': ..}` line (in each shard, the other shard's studies count as
     "absent"; the row thread combines the shards);
   - the number of studies whose status shows "raised", "timeout or crash" or "not replayable".
3. Delete every `Scratch:` path. Remove the worktree with
   `git -C $PL worktree remove --force /home/user/plans-out`. The branch stays.
