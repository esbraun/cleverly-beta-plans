# X141 part 2: C1 held-out confirmation runner brief (cloud)

Status: READY (2026-12-18). What it confirms and its pass rule: `p2/c1-results.md`, "Held-out
confirmation of the amended rule" (declared before it runs; Opus review of C1's results asked
for it). The commands only compare: no study artifact, no verdict. The row thread interprets.

## Placement

One run-only Sonnet medium runner on a fresh 4-core cloud container, about 2 to 3 hours.

- Code: cleverly-tmle **frozen run branch `claude/x141-p2-c1-run`** at `69ac9df02b` (the C1 hook).
  After step 1 never fetch, pull or reset the code clone.
- Script: `rows/X141/p2/c1/confirm/confirm.py` from cleverly-beta-plans `main`.
- Results and checkpoints: cleverly-beta-plans branch `claude/x141-p2-c1-confirm`, folder
  `rows/X141/p2/c1/confirm/out/`.

Cloud machines restart when a session sits idle, which kills background jobs: keep the session
active for the whole run with the foreground wait in step 5 (never end your turn while the run
is alive), push checkpoints as step 5 does, and after any restart resume from step 1 (written
keys are skipped). Do not change code, keys, seeds or commands, and do not rerun to change a
result.

Every code block below is one Bash call, and each starts by sourcing the env file.

## Sequence

**1. Setup, once per container.**

```bash
mkdir -p /tmp/x141cf
cat > /tmp/x141cf/env.sh <<'EOF'
export D=/tmp/x141cf O=/tmp/x141cf/out
export W=/tmp/x141cf/ckpt/rows/X141/p2/c1/confirm/out
export B=claude/x141-p2-c1-confirm
export PY=/tmp/x141cf/venv/bin/python
export SCRIPT=/tmp/x141cf/confirm.py
export PYTHONPATH=/home/user/cleverly-tmle
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
EOF
source /tmp/x141cf/env.sh && cd /home/user/cleverly-tmle
git fetch origin claude/x141-p2-c1-run
git checkout --detach 69ac9df02b
git status --porcelain --untracked-files=no      # must print nothing
UV_PROJECT_ENVIRONMENT=$D/venv uv sync --locked --extra dev
$PY -c "import cleverly; print(cleverly.__file__)"   # must be /home/user/cleverly-tmle/src/cleverly/__init__.py
cd /home/user/cleverly-beta-plans && git fetch origin main && git show origin/main:rows/X141/p2/c1/confirm/confirm.py > $SCRIPT
nproc --all
```

If `uv sync --locked` fails, stop and report; install nothing else.

**2. Checkpoint worktree and push script, once per container.**

```bash
source /tmp/x141cf/env.sh && cd /home/user/cleverly-beta-plans
git worktree prune
if ! git -C /tmp/x141cf/ckpt rev-parse --is-inside-work-tree > /dev/null 2>&1; then
  rm -rf /tmp/x141cf/ckpt
  git ls-remote --exit-code origin refs/heads/$B > /dev/null; code=$?
  if [ $code -eq 0 ]; then git fetch origin $B && git worktree add -B $B /tmp/x141cf/ckpt FETCH_HEAD
  elif [ $code -eq 2 ]; then git fetch origin main && git worktree add -B $B /tmp/x141cf/ckpt origin/main
  else echo "STOP: could not reach the remote; run this block again in a minute"; exit 1; fi
fi
cat > /tmp/x141cf/push.sh <<'EOF'
set -eu
source /tmp/x141cf/env.sh
mkdir -p $W
[ -d $O ] && cp $O/*.json $W/ 2>/dev/null || true
cd /tmp/x141cf/ckpt
git add -A -f rows/X141/p2/c1/confirm/out
git diff --cached --quiet || git commit -qm "X141 part 2 C1 confirmation checkpoint"
git push -q origin HEAD:$B
[ "$(git rev-parse HEAD)" = "$(git ls-remote origin refs/heads/$B | cut -f1)" ] || { echo "branch tip is not the pushed commit"; exit 1; }
EOF
echo ok
```

Never go on to step 3 before this prints `ok`.

**3. Restore, before every launch.** On a first launch this does nothing.

```bash
source /tmp/x141cf/env.sh
if [ -d $W ] && [ ! -e $O ]; then mkdir -p $O && cp $W/*.json $O/ && echo restored $(ls $O | wc -l); fi
```

**4. Launch, and relaunch with the same command.** The script runs the mutation control, then
the 600 keys on all cores, then writes `summary.json`.

```bash
source /tmp/x141cf/env.sh && cd /home/user/cleverly-tmle && mkdir -p $O
cat > $D/all.sh <<'EOF'
source /tmp/x141cf/env.sh
cd /home/user/cleverly-tmle
$PY $SCRIPT $O --jobs $(nproc --all) || exit 1
echo ALL-DONE > $O/done
EOF
if [ -f $D/pid ] && ps -p $(cat $D/pid) -o args= 2>/dev/null | grep -q all.sh; then
  echo "already running as $(cat $D/pid): go to step 5"
else
  rm -f $O/done
  nohup bash $D/all.sh >> $D/stdout.log 2>&1 &
  echo $! > $D/pid; sleep 180; tail -5 $D/stdout.log; ls $O | wc -l
fi
```

The control takes a few minutes before the first key is written.

**5. Wait and push checkpoints.** One call per check, Bash timeout `3300000`. Never end your
turn while the run is alive.

```bash
source /tmp/x141cf/env.sh
python /home/user/cleverly-beta-plans/tools/wait_run.py --pid $(cat $D/pid) --log $D/stdout.log \
  --done-file $O/done --max-minutes 50 --checkpoint-every 30 \
  --progress-cmd "ls $O | grep -c '^riesz.*json$'" \
  --checkpoint-cmd "bash /tmp/x141cf/push.sh"
```

- `running`: call again. If the long Bash timeout is refused, use `--max-minutes 9` with timeout
  `600000` and say so in the report.
- `stopped`: read `tail -30 $D/stdout.log`. If it shows an `AssertionError` (wrong commit, the
  control not caught, a key count other than 600), report that line to the X141 thread and stop.
  Otherwise relaunch (steps 3 and 4) once; if it stops again with the same error, report it and
  stop.
- After a container restart: steps 1 to 5 again.

**6. Finish.** Run `bash /tmp/x141cf/push.sh` once more and report to the X141 thread in one
message: from `summary.json`, `keys`, `crashed`, `declared_match`, `unsettled_keys`,
`amended_run`, `amended_match`, the length of `failed`, `passes`, and `commit`; the core count;
the branch and its pushed commit. Do not interpret, rerun or change anything. Then remove the
worktree (`git -C /home/user/cleverly-beta-plans worktree remove --force /tmp/x141cf/ckpt`) and
delete `/tmp/x141cf`.
