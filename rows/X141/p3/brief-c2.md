# X141 part 3: C2 runner brief (cloud): time and memory of the censored blip fit, main against the candidate

Status: READY (2026-12-18). Plan `p3/plan.md` section 6; predictions recorded first in
`p3/c2-predictions.md`. The commands only measure: no study artifact, no verdict.

## Placement

One run-only Sonnet medium runner on a **fresh 4-core, 15 GB cloud container that runs nothing
else** (timings and memory peaks are the result). Estimated wall time: about 5 hours (paired
cells about 1.5 h, traced runs about 0.5 h, the 300k and 1M cells about 1 h, the R0 cells about
2 h). Everything runs one process at a time.

- Candidate: cleverly-tmle **frozen run branch `claude/x141-p3-run`** at `727b72c529`, cloned at
  `/home/user/cleverly-tmle`. Main: its merge base `a1c65ead94`, a worktree at
  `/tmp/x141c2/main`. For the SNMM R0 check, two more worktrees: `f1be1d38` and `7f92b9e2`.
- The measuring script is the candidate's `tests/diagnostics/x141_p3_c2/run.py`; on main it runs
  with `PYTHONPATH=/tmp/x141c2/main/src:/home/user/cleverly-tmle`, so `cleverly` comes from main.
  Each record names the `cleverly` it imported and its commit.
- Results and checkpoints: cleverly-beta-plans branch `claude/x141-p3-c2-records`, folder
  `rows/X141/p3/c2/`.
- Scratch: `/tmp/x141c2`. The last step deletes it.

Every code block below is one Bash call, and each starts by sourcing the env file.

## Sequence

**1. Setup, once per container.**

```bash
mkdir -p /tmp/x141c2
cat > /tmp/x141c2/env.sh <<'EOF'
export D=/tmp/x141c2 O=/tmp/x141c2/out
export W=/tmp/x141c2/ckpt/rows/X141/p3/c2
export B=claude/x141-p3-c2-records
export PY=/tmp/x141c2/venv/bin/python
export CAND=/home/user/cleverly-tmle MAIN=/tmp/x141c2/main
export HARNESS=/home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
EOF
source /tmp/x141c2/env.sh && cd $CAND
git fetch origin claude/x141-p3-run main
git checkout --detach 727b72c529
git status --porcelain                     # must print nothing
git worktree add --detach $MAIN a1c65ead94
git worktree add --detach $D/f1be1d38 f1be1d38
git worktree add --detach $D/7f92b9e2 7f92b9e2
UV_PROJECT_ENVIRONMENT=$D/venv uv sync --locked --extra dev
for src in $CAND $MAIN; do PYTHONPATH=$src/src $PY -c "import cleverly; print(cleverly.__file__)"; done
nproc --all; free -g | head -2
C=/sys/fs/cgroup/memory$(grep ':memory:' /proc/self/cgroup | cut -d: -f3); echo cgroup $C; ls $C/memory.limit_in_bytes
```

The two `cleverly.__file__` lines must name `$CAND/src/...` and `$MAIN/src/...`. If
`uv sync --locked` fails, stop and report. Report the last line: if it fails, the 300k and 1M
cells run without a cgroup only if step 4's note allows.

**2. Checkpoint worktree and push script, once per container.** As in
`rows/X141/p3/brief-c1.md` step 2, with `/tmp/x141c2/ckpt` for the worktree, `$B` above, and
this push script:

```bash
source /tmp/x141c2/env.sh && cd /home/user/cleverly-beta-plans
git worktree prune
if ! git -C /tmp/x141c2/ckpt rev-parse --is-inside-work-tree > /dev/null 2>&1; then
  rm -rf /tmp/x141c2/ckpt
  git ls-remote --exit-code origin refs/heads/$B > /dev/null; code=$?
  if [ $code -eq 0 ]; then git fetch origin $B && git worktree add -B $B /tmp/x141c2/ckpt FETCH_HEAD
  elif [ $code -eq 2 ]; then git fetch origin main && git worktree add -B $B /tmp/x141c2/ckpt origin/main
  else echo "STOP: could not reach the remote; run this block again in a minute"; exit 1; fi
fi
cat > /tmp/x141c2/push.sh <<'EOF'
set -eu
source /tmp/x141c2/env.sh
mkdir -p $W
cp $O/c2.jsonl $O/done-steps $W/ 2>/dev/null || true
[ -d $O/r0 ] && (cd $O && tar czf $W/r0.tar.gz r0) || true
cd /tmp/x141c2/ckpt
git add -A -f rows/X141/p3/c2
git diff --cached --quiet || git commit -qm "X141 part 3 C2 records checkpoint"
git push -q origin HEAD:$B
[ "$(git rev-parse HEAD)" = "$(git ls-remote origin refs/heads/$B | cut -f1)" ] || { echo "branch tip is not the pushed commit"; exit 1; }
EOF
echo ok
```

**3. Restore, before every launch.**

```bash
source /tmp/x141c2/env.sh && mkdir -p $O
if [ -f $W/c2.jsonl ] && [ ! -f $O/c2.jsonl ]; then
  cp $W/c2.jsonl $W/done-steps $O/ 2>/dev/null; [ -f $W/r0.tar.gz ] && (cd $O && tar xzf $W/r0.tar.gz); echo restored
fi
```

**4. The steps.** The script below runs every step in order, one process at a time, and appends
each finished step's name to `$O/done-steps`; a relaunch skips the finished ones. A step that
was cut off mid-way leaves a partial record at most, which the row thread drops.

- `pilot`: k4-n30000 once on each commit (`time`).
- `pair-<cell>-<i>`: for each of k4-n30000, k8-n30000, k4-n100000, k8-n100000 and i = 1..5,
  one `time` run on each commit, main first when i is odd, candidate first when i is even.
- `trace-<cell>-<commit>`: one `trace` run per cell and commit.
- `big-k8-n300000`, `big-k4-n300000-K2`: the candidate alone (`time`, `--budget 20000000000`),
  each in a child memory cgroup capped at 14 GiB.
- `big-k4-n1000000-K2`: the candidate alone in the same cgroup, only if the k4-n300000-K2 record's
  `peak_above_start * 10 / 3` is at most 13e9 bytes; otherwise the step records `skipped`.
- `r0-<route>-<commit>-<i>`: the audit harness's R0 cell (100k x 100, no censoring, L0, three
  warm repeats) for routes `blip` and `snmm`, on main and the candidate, i = 1..3 alternating
  as above; then `r0-snmm-f1be1d38` and `r0-snmm-7f92b9e2` once each.

```bash
source /tmp/x141c2/env.sh && mkdir -p $O
cat > $D/all.sh <<'EOF'
source /tmp/x141c2/env.sh
cd $CAND
touch $O/done-steps
done_() { grep -qx "$1" $O/done-steps; }
mark() { echo "$1" >> $O/done-steps; }
run() {  # run <commit-dir> <label> <cell> <mode> [extra...]
  local src=$1 label=$2 cell=$3 mode=$4; shift 4
  PYTHONPATH=$src/src:$CAND $PY -m tests.diagnostics.x141_p3_c2.run $cell --mode $mode --label $label --out $O/c2.jsonl "$@"
}
capped() {  # the same, in a child memory cgroup capped at 14 GiB
  local C=/sys/fs/cgroup/memory$(grep ':memory:' /proc/self/cgroup | cut -d: -f3)/x141c2
  mkdir -p $C && echo $((14*1024**3)) > $C/memory.limit_in_bytes || return 1
  ( echo $BASHPID > $C/cgroup.procs && run "$@" )
}
step() { local name=$1; shift; done_ $name && return 0; echo "== $name"; "$@" && mark $name; }
step pilot bash -c "$(declare -f run); run $MAIN main k4-n30000 time && run $CAND cand k4-n30000 time"
for cell in k4-n30000 k8-n30000 k4-n100000 k8-n100000; do
  for i in 1 2 3 4 5; do
    if [ $((i % 2)) -eq 1 ]; then first="$MAIN main"; second="$CAND cand"; else first="$CAND cand"; second="$MAIN main"; fi
    step pair-$cell-$i bash -c "$(declare -f run); run $first $cell time && run $second $cell time"
  done
done
for cell in k4-n30000 k8-n30000 k4-n100000 k8-n100000; do
  step trace-$cell-main run $MAIN main $cell trace
  step trace-$cell-cand run $CAND cand $cell trace
done
step big-k8-n300000 capped $CAND cand k8-n300000 time --budget 20000000000
step big-k4-n300000-K2 capped $CAND cand k4-n300000-K2 time --budget 20000000000
if ! done_ big-k4-n1000000-K2; then
  ok=$($PY -c "
import json
rows=[json.loads(l) for l in open('$O/c2.jsonl') if '\"k4-n300000-K2\"' in l]
r=rows[-1] if rows else None
print(1 if r and not r['error'] and r['peak_above_start']*10/3 <= 13e9 else 0)")
  if [ "$ok" = 1 ]; then step big-k4-n1000000-K2 capped $CAND cand k4-n1000000-K2 time --budget 20000000000
  else echo '{"cell": "k4-n1000000-K2", "skipped": true}' >> $O/c2.jsonl; mark big-k4-n1000000-K2; fi
fi
spec() {  # spec <route> <file>
  printf '{"cell_id": "R0-%s", "route": "%s/evidence/X165/probes/x165_routes.py:%s", "data": {"family": "longitudinal", "censoring": false, "n": 100000, "p": 100}, "learner": "L0", "repeats": 3, "wall_budget_s": 10800}\n' $1 $HARNESS $1 > $2
}
r0() {  # r0 <commit-dir> <label> <route> <i>
  local out=$O/r0/$3-$2-$4; mkdir -p $out; spec $3 $out/spec.json
  (cd $HARNESS && PYTHONPATH=$1/src:$HARNESS $PY -m harness cell $out/spec.json --out $out/cell)
}
for route in blip snmm; do
  for i in 1 2 3; do
    if [ $((i % 2)) -eq 1 ]; then
      step r0-$route-main-$i r0 $MAIN main $route $i; step r0-$route-cand-$i r0 $CAND cand $route $i
    else
      step r0-$route-cand-$i r0 $CAND cand $route $i; step r0-$route-main-$i r0 $MAIN main $route $i
    fi
  done
done
step r0-snmm-f1be1d38 r0 $D/f1be1d38 f1be1d38 snmm 1
step r0-snmm-7f92b9e2 r0 $D/7f92b9e2 7f92b9e2 snmm 1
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
turn while the run is alive: the container restarts when the session sits idle.

```bash
source /tmp/x141c2/env.sh
python /home/user/cleverly-beta-plans/tools/wait_run.py --pid $(cat $D/pid) --log $D/stdout.log \
  --done-file $O/done --max-minutes 50 --checkpoint-every 30 \
  --progress-cmd "wc -l < $O/done-steps" \
  --checkpoint-cmd "bash /tmp/x141c2/push.sh"
```

- `running`: call again. If the long Bash timeout is refused, use `--max-minutes 9` with timeout
  `600000` and say so in the report.
- `stopped`: read `tail -30 $D/stdout.log`. A step that failed is not marked done; relaunch
  (steps 3 and 4) once. If the same step fails again, report its error to the X141 thread and
  stop.
- After a container restart: steps 1 to 5 again.

**6. Finish.** Push once more and report to the X141 thread in one message: the number of lines
in `c2.jsonl`, any record with an `error`, whether the 1M step ran or was skipped, the R0
cells' status lines (`grep -h status $O/r0/*/cell/record.json | head`), the core count and the
records branch commit. Do not interpret or rerun anything.

**7. Clean up.** `rm -rf /tmp/x141c2` after the final push is confirmed; `git -C $CAND worktree
prune` and `git -C /home/user/cleverly-beta-plans worktree prune`.
