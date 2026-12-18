# X141 part 2: C1 runner brief (cloud): streamed against dense Riesz representers, end to end

Status: READY (2026-12-18). C1 design review 1 and its confirmation passed (`p2/c1-design.md`). Plan `p2/plan.md`
section 5. The commands only compare: no study artifact, no verdict. The row thread interprets.

## Placement

Two run-only Sonnet medium runners, each on its own fresh 4-core cloud container. Subsample:
every primary replicate, and every property draw with replicate number below 400 (every group,
cell, arm and n).

| runner | studies, in order | estimated wall time |
| --- | --- | --- |
| `A` | `riesz_direct` | about 5 hours |
| `B` | `riesz_point`, `riesz_regimen`, `riesz_weak_overlap` | about 3 hours |

- Code: cleverly-tmle **frozen run branch `claude/x141-p2-c1-run`** at `69ac9df02b`. The row
  thread never moves it. After step 1 never fetch, pull or reset the code clone.
- Results and checkpoints: cleverly-beta-plans branch `claude/x141-p2-c1-<runner>`
  (`claude/x141-p2-c1-A` or `claude/x141-p2-c1-B`), folder `rows/X141/p2/c1/<runner>/`.
- Each study's shard first runs the hook's mutation control (`control.json`) and refuses to go
  on unless every mutation is caught.

Cloud machines restart when a session sits idle, which kills background jobs: keep the session
active for the whole run with the foreground wait in step 5 (never end your turn while the run
is alive), push checkpoints as step 5 does, and after any restart resume from step 1 (recorded
keys are skipped). Do not change code, keys, seeds or commands, and do not rerun a finished
study to change a result.

Every code block below is one Bash call, and each starts by sourcing the env file.

## Sequence

**1. Setup, once per container.** Set the first line to your runner (`A` or `B`).

```bash
RUNNER=A
mkdir -p /tmp/x141c1
cat > /tmp/x141c1/env.sh <<EOF
export RUNNER=$RUNNER
export D=/tmp/x141c1 O=/tmp/x141c1/out
export W=/tmp/x141c1/ckpt/rows/X141/p2/c1/$RUNNER
export B=claude/x141-p2-c1-$RUNNER
export PY=/tmp/x141c1/venv/bin/python
export PYTHONPATH=/home/user/cleverly-tmle
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
EOF
if [ "$RUNNER" = A ]; then echo "export STUDIES='riesz_direct'" >> /tmp/x141c1/env.sh
else echo "export STUDIES='riesz_point riesz_regimen riesz_weak_overlap'" >> /tmp/x141c1/env.sh; fi
source /tmp/x141c1/env.sh && cd /home/user/cleverly-tmle
git fetch origin claude/x141-p2-c1-run
git checkout --detach 69ac9df02b
git status --porcelain --untracked-files=no      # must print nothing
UV_PROJECT_ENVIRONMENT=$D/venv uv sync --locked --extra dev
$PY -c "import cleverly; print(cleverly.__file__)"   # must be /home/user/cleverly-tmle/src/cleverly/__init__.py
nproc --all
```

If `uv sync --locked` fails, stop and report; install nothing else.

**2. Checkpoint worktree and push script, once per container.**

```bash
source /tmp/x141c1/env.sh && cd /home/user/cleverly-beta-plans
git worktree prune
if ! git -C /tmp/x141c1/ckpt rev-parse --is-inside-work-tree > /dev/null 2>&1; then
  rm -rf /tmp/x141c1/ckpt
  git ls-remote --exit-code origin refs/heads/$B > /dev/null; code=$?
  if [ $code -eq 0 ]; then git fetch origin $B && git worktree add -B $B /tmp/x141c1/ckpt FETCH_HEAD
  elif [ $code -eq 2 ]; then git fetch origin main && git worktree add -B $B /tmp/x141c1/ckpt origin/main
  else echo "STOP: could not reach the remote; run this block again in a minute"; exit 1; fi
fi
cat > /tmp/x141c1/push.sh <<'EOF'
set -eu
source /tmp/x141c1/env.sh
mkdir -p $W
for study in $STUDIES; do
  [ -d $O/$study ] || continue
  rm -rf $W/$study.new && mkdir -p $W/$study.new
  cp $O/$study/header.json $O/$study/control.json $W/$study.new/ 2>/dev/null || true
  for f in $O/$study/records-*.jsonl; do [ -f $f ] && gzip -1 -n < $f > $W/$study.new/$(basename $f).gz; done
  [ -f $O/$study/summary.json ] && cp $O/$study/summary.json $W/$study.new/
  rm -rf $W/$study && mv $W/$study.new $W/$study
done
cd /tmp/x141c1/ckpt
git add -A -f rows/X141/p2/c1
git diff --cached --quiet || git commit -qm "X141 part 2 C1 $RUNNER checkpoint"
git push -q origin HEAD:$B
[ "$(git rev-parse HEAD)" = "$(git ls-remote origin refs/heads/$B | cut -f1)" ] || { echo "branch tip is not the pushed commit"; exit 1; }
EOF
echo ok
```

Never go on to step 3 before this prints `ok`.

**3. Restore, before every launch.** On a first launch this does nothing.

```bash
source /tmp/x141c1/env.sh
for study in $STUDIES; do
  if [ -d $W/$study ] && [ ! -e $O/$study ]; then
    mkdir -p $O/$study && cp $W/$study/*.json $O/$study/ 2>/dev/null
    for f in $W/$study/records-*.jsonl.gz; do [ -f $f ] && gunzip -c $f > $O/$study/$(basename $f .gz); done
    echo restored $study
  fi
done
```

**4. Launch, and relaunch with the same command.** The script runs the studies in order, one
shard each (`1/1`, `--replicates 400`, 4 workers), then writes each study's summary.

```bash
source /tmp/x141c1/env.sh && cd /home/user/cleverly-tmle && mkdir -p $O
cat > $D/all.sh <<'EOF'
source /tmp/x141c1/env.sh
cd /home/user/cleverly-tmle
for study in $STUDIES; do
  if [ ! -f $O/$study/summary.json ]; then
    echo "== $study $(date -u +%H:%M)"
    $PY -m tests.canonical.riesz_equivalence shard $study --shard 1/1 --replicates 400 \
      --output $O/$study --jobs $(nproc --all) || exit 1
    $PY -m tests.canonical.riesz_equivalence summarize $O/$study > $O/$study/summary.json || exit 1
  fi
done
echo ALL-DONE > $O/done
EOF
if [ -f $D/pid ] && ps -p $(cat $D/pid) -o args= 2>/dev/null | grep -q all.sh; then
  echo "already running as $(cat $D/pid): go to step 5"
else
  rm -f $O/done
  nohup bash $D/all.sh >> $D/stdout.log 2>&1 &
  echo $! > $D/pid; sleep 120; tail -5 $D/stdout.log
fi
```

The first lines name each study's keys to fit; the control takes about two minutes first.

**5. Wait and push checkpoints.** One call per check, Bash timeout `3300000`. Never end your
turn while the run is alive.

```bash
source /tmp/x141c1/env.sh
python /home/user/cleverly-beta-plans/tools/wait_run.py --pid $(cat $D/pid) --log $D/stdout.log \
  --done-file $O/done --max-minutes 50 --checkpoint-every 30 \
  --progress-cmd "cat $O/*/records-*.jsonl 2>/dev/null | wc -l" \
  --checkpoint-cmd "bash /tmp/x141c1/push.sh"
```

- `running`: call again. If the long Bash timeout is refused, use `--max-minutes 9` with timeout
  `600000` and say so in the report.
- `stopped`: read `tail -30 $D/stdout.log`. If it says the mutation control was not caught, or
  that the directory was written by another commit or setup, report that line to the X141
  thread and stop. Otherwise relaunch (steps 3 and 4) once; if it stops again with the same
  error, report it and stop.
- After a container restart: steps 1 to 5 again.

**6. Finish.** Run `bash /tmp/x141c1/push.sh` once more and report to the X141 thread in one
message: for each study, from `summary.json`, `keys`, `direct`, `match`, `crashed`, the length
of `mismatched` and `not_direct_with_error`, and the readout's `over` and `missing`; the core
count; the branch and its pushed commit. Do not interpret, rerun or change anything. Then
remove the worktree (`git -C /home/user/cleverly-beta-plans worktree remove --force
/tmp/x141c1/ckpt`) and delete `/tmp/x141c1`.
