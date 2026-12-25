# X336 sizing pilot: runner brief

PRIORITY: fix study

**What it is.** 20,000 fits for each of the seven gated cells of `replicate-thin-projections`, on the pilot's own seed. It sets the sizes of the declared run and is no part of the evidence. About 8 CPU-hours: 2 to 2.5 hours on 4 cores.

**Authority.** Run the commands below and push checkpoints and results to the branch named here. Change no code, seed, size or file of either repository, and do not run anything again to change a result. Do not judge the result: report the table. If something fails, stop, keep every file, and report the traceback.

**Code.** cleverly-tmle, commit `4c3ab3117f0cf6684d48f06c35ca27446c8ffb61` of `claude/project-thread-i9wihp`. cleverly-beta-plans, main.

## Setup

```bash
cat > /tmp/x336.env <<'ENV'
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PLANS=/home/user/cleverly-beta-plans TREE=/home/user/x336-pilot
export CKPT=/home/user/x336-ckpt OUT=/tmp/x336-pilot-out
export BRANCH=x336-pilot-ckpt JOBS=$(nproc --all)
ENV
source /tmp/x336.env
cd /home/user/cleverly-tmle
git fetch origin claude/project-thread-i9wihp
git worktree add --detach "$TREE" 4c3ab3117f0cf6684d48f06c35ca27446c8ffb61
cd "$TREE" && uv sync --locked --python 3.13 --extra dev
git -C "$PLANS" fetch origin main
git -C "$PLANS" worktree add -B "$BRANCH" "$CKPT" origin/main
```

A lean checkout is enough: the pilot reads no study data. If the checkout is lean, add no paths.

If the branch `x336-pilot-ckpt` exists on origin, an earlier runner stopped. Fetch it, check it out in `$CKPT` instead of main, and copy `rows/X336/study/pilot/*.parquet` to `$OUT` before you start. The script skips every chunk it finds.

## Run

```bash
source /tmp/x336.env; mkdir -p "$OUT"; cd "$TREE"
rm -f /tmp/x336-pilot.exit
nohup bash -c '.venv/bin/python "$PLANS/rows/X336/study/pilot.py" --kept 20000 --jobs "$JOBS" --out "$OUT"; echo $? > /tmp/x336-pilot.exit' > /tmp/x336-pilot.log 2>&1 &
echo $! > /tmp/x336-pilot.pid
```

There are 280 chunks (`$OUT/*.parquet`). After a restart of the machine run the same block again, with `$OUT` restored from the checkpoint branch if it is gone.

## Keepalive and checkpoints

```bash
cat > /tmp/x336-ckpt.sh <<'SH'
source /tmp/x336.env
mkdir -p "$CKPT/rows/X336/study/pilot"
cp -n "$OUT"/*.parquet "$CKPT/rows/X336/study/pilot/"
cd "$CKPT"
git add -f --sparse rows/X336/study/pilot
git diff --cached --quiet || git commit -qm "X336: checkpoint of the sizing pilot"
timeout 300 git push -q -u origin "$BRANCH"
SH
source /tmp/x336.env
python "$PLANS/tools/wait_run.py" --pid "$(cat /tmp/x336-pilot.pid)" --log /tmp/x336-pilot.log \
  --done-file /tmp/x336-pilot.exit --progress-cmd 'ls /tmp/x336-pilot-out/*.parquet | wc -l' \
  --checkpoint-cmd 'bash /tmp/x336-ckpt.sh' --checkpoint-every 30 --max-minutes 50
```

Call it with a Bash timeout of `3300000`, again and again until the run ends, and never end your turn before that. If that timeout is refused, use `--max-minutes 9` with `600000`. Do not send messages about checkpoints. If a push is refused, keep the files, go on, and say so in the report.

## Finish

1. `/tmp/x336-pilot.exit` holds 0 and `$OUT` holds 280 files.
2. `cd "$TREE" && .venv/bin/python "$PLANS/rows/X336/study/pilot.py" --read "$OUT" > "$CKPT/rows/X336/study/pilot-20000.txt"`
3. Run `/tmp/x336-ckpt.sh`, then add, commit and push `pilot-20000.txt` on the same branch. Open no pull request.
4. Report to the row's thread, "Build few-row fix for empty arms [X336]": the pushed commit, the exit code, the number of files, wall time, and the whole gate table of `pilot-20000.txt`. A failed gate is no error at this size.

**Scratch.** `/tmp/x336.env`, `/tmp/x336-pilot-out`, `/tmp/x336-pilot.*`, `/tmp/x336-ckpt.sh`, and the worktrees `/home/user/x336-pilot` and `/home/user/x336-ckpt`. After the push, delete them. The row's thread deletes the branch `x336-pilot-ckpt`.
