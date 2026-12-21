# X310 runner brief: pilot P (two-fold single-split coverage, n = 500)

Rev 1, 2026-12-21

**Runner rules.**
- Run-only. Never change code, the driver, seeds, cells or draw counts. Never rerun a finished
  shard to change its result.
- You may commit the checkpoint files this brief names and push them to the checkpoint branch.
  Nothing else is committed, and no PR is opened.
- Report to the X310 thread ("Pilot two-fold coverage check") once, when your shard finishes or
  stops for good. Send nothing about checkpoints.

**What runs.** The scratch pilot driver of plan rev 5 section 5.1 (`rows/X310/plan.md`). It is
descriptive and gates nothing; the row thread reads the merged shards.

**PIN.**
- cleverly-tmle commit `fbfcb13694e7ea7b97a41133b30e1a111b7b2ddd` (main), detached.
- Driver: plans commit `95591cf0219fb349b229ced3f98ccdbeb845f31a`, file
  `rows/X310/pilot/x310_pilot.py`, sha256
  `9fd7563b781d2ee8e84346d30f834e62b74bf189dbf4ca692a770e2ef4d81911`.

**Checkpoint branch:** plans `claude/x310-pilot-ckpt` (exists, at the driver commit).

**Shards.** Three runners, one shard each: runner 1 runs `--shard 1/3`, runner 2 `2/3`, runner 3
`3/3`. Never start the same shard twice, on any machine.

Scratch: `/home/user/x310-run` (the driver copy, the output, logs) and the worktree
`/home/user/x310-ckpt`. Delete both at the end (see "Finish").

## Placement

**Claude Cloud, three 4-core sessions** (guide/studies.md "Where a study runs", option 1).

- Measured rate (smoke on a 4-core Claude Cloud session, 4 jobs, 2026-12-21): seconds per draw,
  all nine fits, no k2r11: tmle:ad 44, ltmle:ad 122, sdr:ad 170, ipsi:ad 187, blip:ad 196, each
  correctly specified cell under 2. The 20 k2r11 draws add about 1.5 CPU-h in all.
- Work: 300 draws per cell, about 62 CPU-h in all, about 21 CPU-h per shard (every shard gets a
  third of every cell's draws).
- Time to a pushed result: about 5.5-6.5 h per shard on 4 cores (plus 10-20% for the pool's
  tail), plus about 1 h for setup and pushes: **about 7-8 h** after the runners start, all three
  in parallel. Every runner's share is far under 24 h.
- Local and Google are slower to a result (the local queue needs the laptop; Google adds an
  operator and VM setup), so neither is used.

## Setup (every runner, and again after any restart)

Write the environment file once, then `source` it at the top of every later Bash call (shell
variables do not carry between calls).

```bash
i=1   # runner 2: i=2, runner 3: i=3
cat > /home/user/x310-env.sh <<EOF
export i=$i
export PY=/home/user/cleverly-tmle/.venv/bin/python
export OUT=/home/user/x310-run/shard-$i
export DRV=/home/user/x310-run/x310_pilot.py
export PYTHONPATH=/home/user/cleverly-tmle/src:/home/user/cleverly-tmle
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
EOF
source /home/user/x310-env.sh
cd /home/user/cleverly-tmle && git fetch -q origin main && git checkout -q --detach fbfcb13694e7ea7b97a41133b30e1a111b7b2ddd
uv sync --locked --python 3.13 --extra dev --extra study
git status --short        # must print nothing
mkdir -p /home/user/x310-run $OUT
git -C /home/user/cleverly-beta-plans fetch -q origin claude/x310-pilot-ckpt
git -C /home/user/cleverly-beta-plans show 95591cf0219fb349b229ced3f98ccdbeb845f31a:rows/X310/pilot/x310_pilot.py > $DRV
sha256sum $DRV            # must be 9fd7563b781d2ee8e84346d30f834e62b74bf189dbf4ca692a770e2ef4d81911
[ -d /home/user/x310-ckpt ] || git -C /home/user/cleverly-beta-plans worktree add -q \
  /home/user/x310-ckpt origin/claude/x310-pilot-ckpt -B x310-pilot-ckpt
$PY -c "import catboost, cleverly, sklearn; print(cleverly.__version__, sklearn.__version__, cleverly.__file__)"
```

The last line must print `0.2.11 1.9.1 /home/user/cleverly-tmle/src/cleverly/__init__.py`. A
different sha256, a dirty tree, a missing `catboost` or a different line is a **STOP**: report it
and do not run.

## Checkpoints

Push the shard's records to the checkpoint branch at least hourly and once more when the shard
finishes, from the worktree, never from the cleverly-tmle checkout.

```bash
source /home/user/x310-env.sh
cat > /home/user/x310-ckpt.sh <<'EOF'
source /home/user/x310-env.sh
cd /home/user/x310-ckpt && git pull -q --no-rebase origin claude/x310-pilot-ckpt \
  && D=ckpt/x310-pilot/shard-$i && mkdir -p $D && cp -a $OUT/. $D/ \
  && find $D \( -name "*.partial" -o -name "*.log" -o -name "*.pid" \) -delete \
  && git add -f $D && (git diff --cached --quiet || git commit -qm "X310 pilot checkpoint: shard $i") \
  && git push -q origin HEAD:claude/x310-pilot-ckpt
EOF
chmod +x /home/user/x310-ckpt.sh
```

- Commit messages end with the attribution lines your session gives (add them to the `-m` text).
- If the push is rejected because the branch moved, run `/home/user/x310-ckpt.sh` again: it pulls
  first.
- If `git push` fails server-side ("commit_refs"), push through the REST git data API (plans
  `guide/environment.md`, "Cloud sessions").

## Run, and keep the session alive

**Launch.** The log and pid go beside the output, never inside it.

```bash
source /home/user/x310-env.sh
cd /home/user/cleverly-tmle
nohup $PY $DRV run --output $OUT --shard $i/3 --jobs $(nproc --all) \
  > /home/user/x310-run/shard-$i.log 2>&1 & echo $! > /home/user/x310-run/shard-$i.pid
```

**Keep the turn going.** Cloud machines restart when a session sits idle, which kills background
jobs, so never end your turn while the shard runs. Each check is one call, with the Bash tool's
timeout at `3300000`:

```bash
source /home/user/x310-env.sh
python /home/user/cleverly-beta-plans/tools/wait_run.py --pid $(cat /home/user/x310-run/shard-$i.pid) \
  --log /home/user/x310-run/shard-$i.log --done-file $OUT/done.json \
  --progress-cmd "find $OUT/records -name '*.json' | wc -l" \
  --checkpoint-cmd "bash /home/user/x310-ckpt.sh" --checkpoint-every 45 --max-minutes 50
```

- On `running`, call it again.
- If the long timeout is refused, or the session paused during a check, use `--max-minutes 9`
  and `--checkpoint-every 8` with timeout `600000`, and say so in your report.
- On `ckpt-failed`, run `bash /home/user/x310-ckpt.sh` by hand to see why, then continue.
- Progress: the shard has 1,000 tasks (records). The heavy adaptive cells run first; the last
  ~500 records (correctly specified cells) take minutes.

**After a restart, or `stopped`:**
1. Read the log tail (`tail -30 /home/user/x310-run/shard-$i.log`). A `SystemExit` message from
   the driver is a **STOP**: report it.
2. Otherwise rerun the Setup.
3. If `$OUT` is missing records the checkpoint branch has, restore them:
   `git -C /home/user/x310-ckpt pull -q --no-rebase origin claude/x310-pilot-ckpt && cp -a /home/user/x310-ckpt/ckpt/x310-pilot/shard-$i/. $OUT/`.
4. Relaunch the **same** command. The driver skips every record present and refuses an output
   written by another configuration or commit.

**Rate check.** If the shard is not done 10 h after launch, tell the X310 thread and keep running.

## Finish (each runner)

1. When `done.json` exists, run `bash /home/user/x310-ckpt.sh` once more and confirm the branch
   holds the shard's 1,000 records:
   `find /home/user/x310-ckpt/ckpt/x310-pilot/shard-$i/records -name '*.json' | wc -l`.
2. Report to the X310 thread: the shard, the record count, the checkpoint commit
   (`git -C /home/user/x310-ckpt rev-parse HEAD`), the wall time, and the last 5 log lines.
3. Then clean up: `git -C /home/user/cleverly-beta-plans worktree remove --force /home/user/x310-ckpt`,
   `git -C /home/user/cleverly-beta-plans branch -D x310-pilot-ckpt`, and
   `rm -rf /home/user/x310-run /home/user/x310-env.sh /home/user/x310-ckpt.sh`.
