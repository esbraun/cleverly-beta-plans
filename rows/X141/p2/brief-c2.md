# X141 part 2: C2 runner brief (cloud): time and memory of the direct Riesz fit, main against the candidate

Status: READY (2026-12-18). Plan `p2/plan.md` section 6; the guard's predictions were recorded
first in `p2/evidence/c2-predictions.json`. The commands only measure: no study artifact, no
verdict. The row thread interprets the records.

## Placement

One run-only Sonnet medium runner on a **fresh 4-core, 15 GB cloud container that runs nothing
else** (timings and memory peaks are the result). Estimated wall time: about 4 hours for the
paired cells and the 400k and 1M x 2 cells, plus up to 8 hours for the last cell
(`arm-n1000000-d3`). Everything runs one process at a time, one BLAS thread.

- Candidate: cleverly-tmle **frozen run branch `claude/x141-p2-run`** at `eb3615903b`, cloned at
  `/home/user/cleverly-tmle`. Main: the merge base `f496e7150e`, a worktree at `/tmp/x141p2/main`.
- The measuring script is the candidate's `tests/diagnostics/x141_p2_c2/run.py`; on main it runs
  with `PYTHONPATH=/tmp/x141p2/main/src:/home/user/cleverly-tmle`, so `cleverly` comes from main
  and `tests` from the candidate. Each record names the `cleverly` it imported and its commit.
- Results and checkpoints: cleverly-beta-plans branch `claude/x141-p2-c2-records`, folder
  `rows/X141/p2/c2/`.
- Scratch: `/tmp/x141p2`. The last step deletes it.

Cloud machines restart when a session sits idle, which kills background jobs: keep the session
active for the whole run with the foreground wait in step 5 (never end your turn while the run
is alive), push checkpoints as step 5 does, and after any restart resume from step 1 (finished
steps are skipped). Do not change code, cells, seeds or commands, and do not rerun a finished
step to change a result.

Every code block below is one Bash call, and each starts by sourcing the env file.

## Sequence

**1. Setup, once per container.**

```bash
mkdir -p /tmp/x141p2
cat > /tmp/x141p2/env.sh <<'EOF'
export D=/tmp/x141p2 O=/tmp/x141p2/out
export W=/tmp/x141p2/ckpt/rows/X141/p2/c2
export B=claude/x141-p2-c2-records
export PY=/tmp/x141p2/venv/bin/python
export CAND=/home/user/cleverly-tmle MAIN=/tmp/x141p2/main
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
EOF
source /tmp/x141p2/env.sh && cd $CAND
git fetch origin claude/x141-p2-run main
git checkout --detach eb3615903b
git status --porcelain                     # must print nothing
git worktree add --detach $MAIN f496e7150e
UV_PROJECT_ENVIRONMENT=$D/venv uv sync --locked --extra dev
for src in $CAND $MAIN; do PYTHONPATH=$src/src $PY -c "import cleverly; print(cleverly.__file__)"; done
nproc --all; free -g | head -2
C=/sys/fs/cgroup/memory$(grep ':memory:' /proc/self/cgroup | cut -d: -f3); echo cgroup $C; ls $C/memory.limit_in_bytes
```

The two `cleverly.__file__` lines must name `$CAND/src/...` and `$MAIN/src/...`. If
`uv sync --locked` fails, stop and report. If the last line fails (no memory cgroup), the big
cells run without the 14 GiB cap; say so in the report.

**2. Checkpoint worktree and push script, once per container.**

```bash
source /tmp/x141p2/env.sh && cd /home/user/cleverly-beta-plans
git worktree prune
if ! git -C /tmp/x141p2/ckpt rev-parse --is-inside-work-tree > /dev/null 2>&1; then
  rm -rf /tmp/x141p2/ckpt
  git ls-remote --exit-code origin refs/heads/$B > /dev/null; code=$?
  if [ $code -eq 0 ]; then git fetch origin $B && git worktree add -B $B /tmp/x141p2/ckpt FETCH_HEAD
  elif [ $code -eq 2 ]; then git fetch origin main && git worktree add -B $B /tmp/x141p2/ckpt origin/main
  else echo "STOP: could not reach the remote; run this block again in a minute"; exit 1; fi
fi
cat > /tmp/x141p2/push.sh <<'EOF'
set -eu
source /tmp/x141p2/env.sh
mkdir -p $W
cp $O/c2.jsonl $O/done-steps $W/ 2>/dev/null || true
cd /tmp/x141p2/ckpt
git add -A -f rows/X141/p2/c2
git diff --cached --quiet || git commit -qm "X141 part 2 C2 records checkpoint"
git push -q origin HEAD:$B
[ "$(git rev-parse HEAD)" = "$(git ls-remote origin refs/heads/$B | cut -f1)" ] || { echo "branch tip is not the pushed commit"; exit 1; }
EOF
echo ok
```

**3. Restore, before every launch.**

```bash
source /tmp/x141p2/env.sh && mkdir -p $O
if [ -f $W/c2.jsonl ] && [ ! -f $O/c2.jsonl ]; then
  cp $W/c2.jsonl $W/done-steps $O/ 2>/dev/null; echo restored
fi
```

**4. The steps.** The script runs every step in order, one process at a time, and appends each
finished step's name to `$O/done-steps`; a relaunch skips the finished ones. A step cut off
mid-way leaves a partial record at most, which the row thread drops.

- `pair-<cell>-<i>`: for each paired cell and i = 1..5, one `time` run on each commit, main
  first when i is odd, the candidate first when i is even. The paired cells, in order:
  `arm-n30000-d3` (the noise pilot), `arm-n2000-d3`, `arm-n8000-d3`, `arm-n100000-d3`,
  `policy-n100000-d2`, `arm-n30000-d3-appendix`, `ltmle-n30000-d3`.
- `nocache-<i>`: `arm-n30000-d3-appendix` on the candidate with `--no-cache`, i = 1..5.
- `big-arm-n400000-d3` (cap 3 h), `big-arm-n1000000-d2` (cap 2 h), then last
  `big-arm-n1000000-d3` (cap 8 h): the candidate alone, each in a child memory cgroup capped at
  14 GiB. Main is not run on these (it runs out of memory at 400,000 rows). A step that hits
  its cap records `timeout` and is marked done.

```bash
source /tmp/x141p2/env.sh && mkdir -p $O
cat > $D/all.sh <<'EOF'
source /tmp/x141p2/env.sh
cd $CAND
touch $O/done-steps
done_() { grep -qx "$1" $O/done-steps; }
mark() { echo "$1" >> $O/done-steps; }
run() {  # run <commit-dir> <label> <cell> [extra...]
  local src=$1 label=$2 cell=$3; shift 3
  PYTHONPATH=$src/src:$CAND $PY -m tests.diagnostics.x141_p2_c2.run $cell --mode time --label $label --out $O/c2.jsonl "$@"
}
capped() {  # capped <seconds> <cell>: the candidate in a child cgroup capped at 14 GiB
  local secs=$1 cell=$2
  local C=/sys/fs/cgroup/memory$(grep ':memory:' /proc/self/cgroup | cut -d: -f3)/x141p2
  if mkdir -p $C 2>/dev/null && echo $((14*1024**3)) > $C/memory.limit_in_bytes; then
    ( echo $BASHPID > $C/cgroup.procs && timeout $secs bash -c "$(declare -f run); run $CAND cand $cell" )
  else
    timeout $secs bash -c "$(declare -f run); run $CAND cand $cell"
  fi
  local code=$?
  [ $code -eq 124 ] && echo "{\"cell\": \"$cell\", \"label\": \"cand\", \"timeout\": $secs}" >> $O/c2.jsonl
  [ $code -eq 0 ] || [ $code -eq 124 ]
}
step() { local name=$1; shift; done_ $name && return 0; echo "== $name $(date -u +%H:%M)"; "$@" && mark $name; }
for cell in arm-n30000-d3 arm-n2000-d3 arm-n8000-d3 arm-n100000-d3 policy-n100000-d2 arm-n30000-d3-appendix ltmle-n30000-d3; do
  for i in 1 2 3 4 5; do
    if [ $((i % 2)) -eq 1 ]; then first="$MAIN main"; second="$CAND cand"; else first="$CAND cand"; second="$MAIN main"; fi
    step pair-$cell-$i bash -c "$(declare -f run); run $first $cell && run $second $cell"
  done
done
for i in 1 2 3 4 5; do
  step nocache-$i run $CAND cand arm-n30000-d3-appendix --no-cache
done
step big-arm-n400000-d3 capped 10800 arm-n400000-d3
step big-arm-n1000000-d2 capped 7200 arm-n1000000-d2
step big-arm-n1000000-d3 capped 28800 arm-n1000000-d3
echo ALL-DONE > $O/done
EOF
if [ -f $D/pid ] && ps -p $(cat $D/pid) -o args= 2>/dev/null | grep -q all.sh; then
  echo "already running as $(cat $D/pid): go to step 5"
else
  rm -f $O/done
  nohup bash $D/all.sh >> $D/stdout.log 2>&1 &
  echo $! > $D/pid; sleep 60; tail -5 $D/stdout.log
fi
```

**5. Wait and push checkpoints.** One call per check, Bash timeout `3300000`. Never end your
turn while the run is alive.

```bash
source /tmp/x141p2/env.sh
python /home/user/cleverly-beta-plans/tools/wait_run.py --pid $(cat $D/pid) --log $D/stdout.log \
  --done-file $O/done --max-minutes 50 --checkpoint-every 30 \
  --progress-cmd "wc -l < $O/done-steps" \
  --checkpoint-cmd "bash /tmp/x141p2/push.sh"
```

- `running`: call again. If the long Bash timeout is refused, use `--max-minutes 9` with timeout
  `600000` and say so in the report.
- `stopped`: read `tail -30 $D/stdout.log`. A step that failed is not marked done; relaunch
  (steps 3 and 4) once. If the same step fails again, report its error to the X141 thread and
  stop.
- After a container restart: steps 1 to 5 again.

**6. Finish.** Run `bash /tmp/x141p2/push.sh` once more, then report to the X141 thread in one
message: the number of lines in `c2.jsonl`, any record with an `error` or `timeout`, the core
count, whether the memory cgroup was available, and the pushed commit of
`claude/x141-p2-c2-records`. Then delete `/tmp/x141p2` and the worktree
(`git -C /home/user/cleverly-tmle worktree remove --force /tmp/x141p2/main`). Do not open a PR:
the row thread registers the records.
